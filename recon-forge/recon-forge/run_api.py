#!/usr/bin/env python
"""Launch REST API"""
import reconforge.api

if __name__ == "__main__":
    reconforge.api.app.run(host='0.0.0.0', port=5000, debug=True)
