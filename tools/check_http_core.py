#!/usr/bin/env python3
"""Tests the HTTP core of the Web Toolkit's Web Server.incl - the portable C between its "HTTP core" markers, with the
FastCGI core it builds on - here, where FutureBasic cannot run: compiled with the C compiler, then

    1. by hand: requests parsed into the parameters nginx would pass (REQUEST_METHOD, DOCUMENT_URI decoded,
       QUERY_STRING, HTTP_COOKIE, CONTENT_LENGTH ...), a body in pieces, every incomplete prefix waiting for more,
       broken requests refused; CGI answers made into HTTP responses (Status, Content-Length, HEAD without a body)
    2. a real server built from the same core, asked by Python's HTTP client: GET with a cookie, POST with a body,
       a large reply, HEAD, a 404, a refused request

    python3 tools/check_http_core.py
"""
import http.client
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MODULE = os.path.join(HERE, '..', 'src', 'WebToolkit', 'Web Server.incl')


def between(text, start, end):
    a = text.index(start)
    b = text.index(end, a) + len(end)
    return text[a:b]


HARNESS = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
%(core)s

static int failures = 0;
#define CHECK(c, what) do { if (c) printf("PASS  %%s\n", what); else { printf("FAIL  %%s\n", what); failures++; } } while (0)

static int parse(const char *text, fcgi_request *r) { return http_parse((const unsigned char *)text, strlen(text), r); }

static void unit(void) {
    fcgi_request r;
    const char *get = "GET /fbweb/web%%2Ejs?x=1&y=two HTTP/1.1\r\nHost: 127.0.0.1:8090\r\nCookie: fbweb=abc\r\nAccept-Language:  en \r\n\r\n";
    CHECK(parse(get, &r) == 1, "a GET parses");
    CHECK(strcmp(fcgi_param(&r, "REQUEST_METHOD"), "GET") == 0, "REQUEST_METHOD");
    CHECK(strcmp(fcgi_param(&r, "DOCUMENT_URI"), "/fbweb/web.js") == 0, "DOCUMENT_URI: the path, decoded, without the query");
    CHECK(strcmp(fcgi_param(&r, "REQUEST_URI"), "/fbweb/web%%2Ejs?x=1&y=two") == 0, "REQUEST_URI as sent");
    CHECK(strcmp(fcgi_param(&r, "QUERY_STRING"), "x=1&y=two") == 0, "QUERY_STRING");
    CHECK(strcmp(fcgi_param(&r, "HTTP_COOKIE"), "fbweb=abc") == 0, "HTTP_COOKIE");
    CHECK(strcmp(fcgi_param(&r, "HTTP_ACCEPT_LANGUAGE"), "en") == 0, "a header: HTTP_, upper case, - as _, spaces trimmed");
    CHECK(strcmp(fcgi_param(&r, "SERVER_PROTOCOL"), "HTTP/1.1") == 0 && r.bodyLength == 0, "SERVER_PROTOCOL; no body");
    fcgi_request_free(&r);

    const char *post = "POST /fbweb/event HTTP/1.1\r\nContent-Type: application/json\r\nContent-Length: 16\r\n\r\n{\"widget\":\"add\"}";
    size_t total = strlen(post);
    CHECK(parse(post, &r) == 1, "a POST parses");
    CHECK(strcmp(fcgi_param(&r, "CONTENT_TYPE"), "application/json") == 0 && strcmp(fcgi_param(&r, "CONTENT_LENGTH"), "16") == 0, "CONTENT_TYPE, CONTENT_LENGTH");
    CHECK(r.bodyLength == 16 && strcmp((char *)r.body, "{\"widget\":\"add\"}") == 0, "the body");
    fcgi_request_free(&r);
    int partial = 1;
    for (size_t cut = 0; cut < total; cut++) { if (http_parse((const unsigned char *)post, cut, &r) != 0) partial = 0; fcgi_request_free(&r); }
    CHECK(partial, "every incomplete prefix waits for more (a request split across reads)");

    CHECK(parse("get / HTTP/1.1\r\n\r\n", &r) == -1, "a method in lower case is refused");
    CHECK(parse("GET index HTTP/1.1\r\n\r\n", &r) == -1, "a target that is not a path is refused");
    CHECK(parse("GET / SPDY/3\r\n\r\n", &r) == -1, "another protocol is refused");
    CHECK(parse("GET /a%%00b HTTP/1.1\r\n\r\n", &r) == -1, "a NUL in the path is refused");
    CHECK(parse("GET /a%%zz HTTP/1.1\r\n\r\n", &r) == -1, "a broken %%-escape is refused");
    CHECK(parse("POST / HTTP/1.1\r\nTransfer-Encoding: chunked\r\n\r\n", &r) == -1, "a chunked body is refused");
    CHECK(parse("POST / HTTP/1.1\r\nContent-Length: 99999999\r\n\r\n", &r) == -1, "a body over 1 MB is refused");
    CHECK(parse("GET / HTTP/1.1\r\nNoColon\r\n\r\n", &r) == -1, "a header without a colon is refused");
    char *huge = malloc(70000); memset(huge, 'a', 69999); huge[69999] = 0; memcpy(huge, "GET /", 5);
    CHECK(parse(huge, &r) == -1, "a head over 64 KB without its end is refused");
    free(huge);

    size_t n;
    const char *cgi = "Status: 404 Not Found\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Length: 3\r\n\r\nNot found";
    unsigned char *out = http_response((const unsigned char *)cgi, strlen(cgi), 0, &n);
    out = realloc(out, n + 1); out[n] = 0;
    CHECK(strncmp((char *)out, "HTTP/1.1 404 Not Found\r\n", 24) == 0, "Status becomes the status line");
    CHECK(strstr((char *)out, "Status:") == NULL && strstr((char *)out, "Content-Length: 3\r\n") == NULL, "Status and the CGI's own Content-Length are not passed on");
    CHECK(strstr((char *)out, "Content-Type: text/plain; charset=utf-8\r\n") != NULL, "other headers are passed on");
    CHECK(strstr((char *)out, "Content-Length: 9\r\nConnection: close\r\n\r\nNot found") != NULL, "Content-Length of the body, Connection: close, the body");
    free(out);
    const char *ok = "Content-Type: text/html\r\n\r\n<p>hi</p>";
    out = http_response((const unsigned char *)ok, strlen(ok), 1, &n);
    out = realloc(out, n + 1); out[n] = 0;
    CHECK(strncmp((char *)out, "HTTP/1.1 200 OK\r\n", 17) == 0, "no Status: 200 OK");
    CHECK(strstr((char *)out, "Content-Length: 9\r\n") != NULL && strstr((char *)out, "<p>") == NULL, "HEAD: the length, no body");
    free(out);
}

/* the server: one request per connection, answered from the parameters (as Web Server.incl's Mac side does) */
static void serve(int port) {
    int s = socket(AF_INET, SOCK_STREAM, 0), yes = 1;
    struct sockaddr_in a; memset(&a, 0, sizeof a);
    setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &yes, sizeof yes);
    a.sin_family = AF_INET; a.sin_port = htons(port); a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (bind(s, (struct sockaddr *)&a, sizeof a) < 0 || listen(s, 16) < 0) { perror("bind"); exit(2); }
    printf("READY\n"); fflush(stdout);
    for (;;) {
        int c = accept(s, NULL, NULL);
        unsigned char *buf = malloc(2000000); size_t len = 0; int state = 0; fcgi_request r;
        while (state == 0) {
            ssize_t n = read(c, buf + len, 65536);
            if (n <= 0) break;
            len += n;
            state = http_parse(buf, len, &r);
        }
        char *cgi = malloc(400000);
        if (state < 0) { const char *bad = "HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"; write(c, bad, strlen(bad)); }
        else if (state == 1) {
            const char *path = fcgi_param(&r, "DOCUMENT_URI");
            if (strcmp(path, "/big") == 0) { strcpy(cgi, "Content-Type: text/plain\r\n\r\n"); size_t at = strlen(cgi); memset(cgi + at, 'z', 300000); cgi[at + 300000] = 0; }
            else if (strcmp(path, "/missing") == 0) strcpy(cgi, "Status: 404 Not Found\r\nContent-Type: text/plain\r\n\r\nNot found");
            else snprintf(cgi, 400000, "Content-Type: text/plain\r\nSet-Cookie: fbweb=new\r\n\r\n%%s %%s cookie=%%s body=%%s", fcgi_param(&r, "REQUEST_METHOD"), path, fcgi_param(&r, "HTTP_COOKIE"), (char *)r.body);
            size_t n; unsigned char *out = http_response((unsigned char *)cgi, strlen(cgi), strcmp(fcgi_param(&r, "REQUEST_METHOD"), "HEAD") == 0, &n);
            size_t at = 0; while (at < n) { ssize_t w = write(c, out + at, n - at); if (w <= 0) break; at += w; }
            free(out); fcgi_request_free(&r);
        }
        free(cgi); free(buf); close(c);
    }
}

int main(int argc, char **argv) {
    if (argc > 1) { serve(atoi(argv[1])); return 0; }
    unit();
    printf("%%d failed\n", failures);
    return failures ? 1 : 0;
}
'''


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def main():
    text = open(MODULE, encoding='utf-8', newline='').read().replace('\r', '\n')
    core = between(text, '/* --- FastCGI core', '/* --- end FastCGI core --- */') + '\n' + \
        between(text, '/* --- HTTP core', '/* --- end HTTP core --- */')
    cc = shutil.which('cc') or shutil.which('gcc') or shutil.which('clang')
    if cc is None:
        print('check_http_core: no C compiler - skipped')
        return 0
    work = tempfile.mkdtemp()
    failures = 0
    try:
        source = os.path.join(work, 'http_core_test.c')
        binary = os.path.join(work, 'http_core_test')
        with open(source, 'w') as f:
            f.write(HARNESS % {'core': core})
        build = subprocess.run([cc, '-std=c99', '-D_DEFAULT_SOURCE', '-Wall', '-Werror', '-Wno-unused-function', '-o', binary, source],
                               capture_output=True, text=True)
        if build.returncode != 0:
            print(build.stderr)
            print('FAIL  the HTTP core compiles')
            return 1
        print('PASS  the HTTP core compiles (-Wall -Werror)')
        unit = subprocess.run([binary], capture_output=True, text=True)
        print(unit.stdout, end='')
        failures += unit.returncode

        port = free_port()
        server = subprocess.Popen([binary, str(port)], stdout=subprocess.PIPE, text=True)
        try:
            server.stdout.readline()

            def check(ok, what):
                nonlocal failures
                print(('PASS  ' if ok else 'FAIL  ') + what)
                if not ok:
                    failures += 1

            def ask(method, path, body=None, headers=None):
                c = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
                c.request(method, path, body=body, headers=headers or {})
                r = c.getresponse()
                data = r.read()
                c.close()
                return r, data

            r, data = ask('GET', '/page%20one?x=1', headers={'Cookie': 'fbweb=abc'})
            check(r.status == 200 and data == b'GET /page one cookie=fbweb=abc body=', 'live: a GET with a cookie, its path decoded')
            check(r.getheader('Set-Cookie') == 'fbweb=new', 'live: the answer\'s headers reach the browser')
            r, data = ask('POST', '/fbweb/event', body='{"widget":"add"}', headers={'Content-Type': 'application/json'})
            check(r.status == 200 and data.endswith(b'body={"widget":"add"}'), 'live: a POST with a body')
            r, data = ask('GET', '/big')
            check(r.status == 200 and len(data) == 300000, 'live: a large reply (300 KB)')
            r, data = ask('HEAD', '/x')
            check(r.status == 200 and data == b'' and int(r.getheader('Content-Length')) > 0, 'live: HEAD, the length and no body')
            r, data = ask('GET', '/missing')
            check(r.status == 404 and data == b'Not found', 'live: a 404 from the handler')
            with socket.create_connection(('127.0.0.1', port), timeout=10) as s:
                s.sendall(b'BREW /pot HTTP/1.1\r\nTransfer-Encoding: chunked\r\n\r\n')
                answer = s.recv(200)
            check(answer.startswith(b'HTTP/1.1 400 '), 'live: a refused request gets 400')
        finally:
            server.kill()
    finally:
        shutil.rmtree(work)
    print('check_http_core: %s' % ('all passed' if failures == 0 else '%d failed' % failures))
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
