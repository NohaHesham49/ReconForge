#!/usr/bin/env python
"""Launch Flask Web UI"""
from reconforge.web.app import create_web_app

if __name__ == "__main__":
    app = create_web_app('http://localhost:5000')
    app.run(host='0.0.0.0', port=8000, debug=False)
