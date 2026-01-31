import os
import sys
import unittest.mock
import runpy
import pytest

def test_app_debug_is_false_by_default():
    """
    Verify that app.run() is called with debug=False by default (or via env var),
    ensuring the critical security vulnerability is fixed.
    """
    # Ensure clean env
    old_env = os.environ.get('FLASK_DEBUG')
    if 'FLASK_DEBUG' in os.environ:
        del os.environ['FLASK_DEBUG']

    try:
        with unittest.mock.patch('flask.Flask.run') as mock_run:
            # Execute app.py as __main__
            # We assume app.py is in the current working directory
            runpy.run_path('app.py', run_name='__main__')

            # Verify call
            assert mock_run.called
            args, kwargs = mock_run.call_args

            # Debug should be False
            assert kwargs.get('debug') is False, "app.run() was called with debug=True! This is a security vulnerability."

    finally:
        if old_env is not None:
            os.environ['FLASK_DEBUG'] = old_env

def test_app_debug_can_be_enabled_via_env():
    """
    Verify that debug mode can be enabled via environment variable if needed (e.g. for dev).
    """
    old_env = os.environ.get('FLASK_DEBUG')
    os.environ['FLASK_DEBUG'] = 'true'

    try:
         with unittest.mock.patch('flask.Flask.run') as mock_run:
            runpy.run_path('app.py', run_name='__main__')

            assert mock_run.called
            args, kwargs = mock_run.call_args
            assert kwargs.get('debug') is True
    finally:
        if old_env is None:
            del os.environ['FLASK_DEBUG']
        else:
            os.environ['FLASK_DEBUG'] = old_env
