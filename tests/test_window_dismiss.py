# coding=utf-8
"""Repeated Back on a window that dismisses itself from Kodi's window stack.

WindowXML.close() goes back from the active window, whichever object it is called on. Input can arrive twice for
the same window before the first press has been handled.
"""
from __future__ import absolute_import

from unittest.mock import patch

from lib.windows import kodigui
from tests.base import KodiTestCase, ensure_plex_interface
from tests.test_dropdown import FakeAction

BACK = kodigui.xbmcgui.ACTION_NAV_BACK


class Child(kodigui.ControlledWindow):
    windowId = 13013  # the stub has no native constructor
    dismissOnClose = True


class RepeatedBackTest(KodiTestCase):
    def setUp(self):
        super(RepeatedBackTest, self).setUp()
        ensure_plex_interface()
        self.stack = ['home', 'parent', 'child']
        patcher = patch.object(kodigui.xbmcgui.WindowXML, 'close', lambda window: self.stack.pop())
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_repeated_back_keeps_the_parent(self):
        window = Child()
        window.onAction(FakeAction(BACK))
        window.onAction(FakeAction(BACK))
        self.assertTrue(window.closing())
        self.assertEqual(self.stack, ['home', 'parent'])

    def test_window_can_be_dismissed_again_after_reopening(self):
        window = Child()
        window.onAction(FakeAction(BACK))
        self.stack.append('child')
        window.show()
        window.onAction(FakeAction(BACK))
        self.assertEqual(self.stack, ['home', 'parent'])
