# -*- coding: utf-8 -*-
"""
Server chạy thử trang tổng hợp game trên máy, giống hệt khi đưa lên Vercel:
  - Các file tĩnh (index.html, games/, cyberesc/ ...) phục vụ như `python -m http.server`.
  - /football/... chạy app Flask Football Manager (giống api/football/index.py trên Vercel).
Trước đây run_web_local.bat chỉ chạy server tĩnh nên bấm vào Football Manager bị lỗi 404.

Chạy: python tools/web_local_server.py  (cần Flask, Flask-SQLAlchemy)
"""
import mimetypes
import os
import sys

from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.serving import run_simple
from werkzeug.utils import redirect
from werkzeug.wrappers import Request, Response

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FM_DIR = os.path.join(ROOT, 'football_manager_web')
HOST, PORT = '127.0.0.1', int(os.environ.get('PORT', '8000'))


def load_football_app():
    """Nạp app Flask Football Manager (dùng database ở football_manager_web/instance như khi chạy riêng)."""
    sys.path.insert(0, FM_DIR)
    cwd = os.getcwd()
    os.chdir(FM_DIR)
    try:
        from football import create_app
        return create_app()
    finally:
        os.chdir(cwd)


@Request.application
def static_site(request):
    """Phục vụ file tĩnh trong thư mục gốc; đường dẫn thư mục thì trả index.html."""
    rel = request.path.lstrip('/')
    full = os.path.abspath(os.path.join(ROOT, rel))
    if not full.startswith(ROOT):
        return Response('Forbidden', status=403)
    if os.path.isdir(full):
        if not request.path.endswith('/'):
            return redirect(request.path + '/', code=301)
        full = os.path.join(full, 'index.html')
    if not os.path.isfile(full):
        return Response('404 - Không tìm thấy: ' + request.path, status=404, mimetype='text/plain')
    mime = mimetypes.guess_type(full)[0] or 'application/octet-stream'
    with open(full, 'rb') as f:
        resp = Response(f.read(), mimetype=mime)
    resp.headers['Cache-Control'] = 'no-cache'
    return resp


def build_app():
    return DispatcherMiddleware(static_site, {'/football': load_football_app()})


if __name__ == '__main__':
    print(f'Trang tong hop game: http://{HOST}:{PORT}/')
    print(f'Football Manager:    http://{HOST}:{PORT}/football/')
    run_simple(HOST, PORT, build_app(), threaded=True, use_reloader=False)
