import unittest
from check_range_dialog_owner import check

SOURCE = '''
const [portal,setPortal] = useState<HTMLDivElement|null>(null);
<DialogContent className="premium-range-dialog-owner">
<div className="premium-range-dialog-body">
<DateRangePicker><DateField.Group><DateField.Input slot="start"/><DateField.Input slot="end"/><DateRangePicker.Trigger/></DateField.Group><DateRangePicker.Popover UNSTABLE_portalContainer={portal??undefined}>
<RangeCalendar/></DateRangePicker.Popover></DateRangePicker>
</div><div ref={setPortal} className="premium-range-portal-host"/>
</DialogContent>'''
ENTRY = 'import "./range-dialog-owner.css"'
CSS = '.premium-range-dialog-owner .premium-range-dialog-body{}.premium-range-portal-host{}.range-calendar__header{}'

class RangeDialogOwnerTests(unittest.TestCase):
    def test_literal_bound(self):
        self.assertEqual(check(SOURCE, ENTRY, CSS), [])
    def test_wrong_owner(self):
        self.assertTrue(check(SOURCE.replace('DialogContent className', 'section className'), ENTRY, CSS))
    def test_wrong_portal(self):
        self.assertTrue(check(SOURCE.replace('portal??undefined', 'other??undefined'), ENTRY, CSS))
    def test_missing_body(self):
        self.assertTrue(check(SOURCE.replace('premium-range-dialog-body', 'other'), ENTRY, CSS))
    def test_missing_compound_anchor(self):
        self.assertTrue(check(SOURCE.replace("DateField.Group", "div"), ENTRY, CSS))
    def test_missing_css(self):
        self.assertTrue(check(SOURCE, 'import "./other.css"', CSS))
        self.assertTrue(check(SOURCE, ENTRY, '.range-calendar__header{}'))
    def test_portal_inside_unclosed_body(self):
        self.assertTrue(check(SOURCE.replace('</div><div ref', '<div ref'), ENTRY, CSS))


EXACT = SOURCE.replace("const [portal", "import {useNestedCalendarReturnFocus} from './use-nested-calendar-return-focus';\nconst handoff=useNestedCalendarReturnFocus({outerOpen:outer,innerOpen:open,portal,trigger});\nconst [portal").replace('<DialogContent className="premium-range-dialog-owner">','<DialogContent className="premium-range-dialog-owner" onEscapeKeyDown={e=>{if(ownsNestedCalendarEscape({open,portal})){e.preventDefault();handoff.markInnerEscape();setOpen(false)}}}>').replace('<DateRangePicker>', '<DateRangePicker onOpenChange={v=>{if(v)handoff.invalidate();setOpen(v)}}>').replace('<DateRangePicker.Trigger/>','<DateRangePicker.Trigger ref={trigger}/>')

class ExactReturnTests(unittest.TestCase):
    def test_real_literal_return_binding(self):
        self.assertEqual(check(EXACT, ENTRY, CSS, True), [])
    def test_base_gate_alone_does_not_certify_exact_return(self):
        self.assertEqual(check(SOURCE, ENTRY, CSS), [])
        self.assertTrue(check(SOURCE, ENTRY, CSS, True))
    def test_wrong_trigger_portal_and_handler(self):
        for text in (EXACT.replace("ref={trigger}", "ref={other}"), EXACT.replace("portal,trigger", "portal:other,trigger"), EXACT.replace("handoff.markInnerEscape()", "other.markInnerEscape()"), EXACT.replace("handoff.invalidate()", "other.invalidate()")):
            self.assertTrue(check(text, ENTRY, CSS, True))
    def test_unrelated_handler_does_not_satisfy_actual_owner(self):
        mismatched=EXACT.replace("handoff.markInnerEscape()", "other.markInnerEscape()")
        mismatched='<DialogContent onEscapeKeyDown={e=>handoff.markInnerEscape()}/>'+mismatched
        self.assertTrue(check(mismatched, ENTRY, CSS, True))
