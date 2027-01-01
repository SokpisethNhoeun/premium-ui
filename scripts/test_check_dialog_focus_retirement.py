import copy,unittest
from check_dialog_focus_retirement import evaluate
def case():
    def e(t,ms,**kw):
        return dict(type=t,ms=ms,trusted=None,commandTarget=False,targetHeading=False,activeHeading=True,route="spaces",headingText="Spaces",oldConnected=False,oldState="closed",bodyPointer="auto",**kw)
    # Avoid duplicate keys when setting per-event flags.
    def row(t,ms,**kw):
        value=e(t,ms);value.update(kw);return value
    return dict(label="test",destination="spaces",headingText="Spaces",complete=True,openGuard=True,errors=[],
        events=[row("pointerdown",None,trusted=True,commandTarget=True),row("pointerup",None,trusted=True,commandTarget=True),row("click",0,trusted=True,commandTarget=True),
                row("focusin",7,targetHeading=True),row("old-autofocus",12),row("end",300)])
class Tests(unittest.TestCase):
    def test_heading_survives_actual_old_autofocus(self):
        r=evaluate(case());self.assertTrue(r["pass"]);self.assertTrue(r["heading_before_old_autofocus"])
    def test_stale_fallback_cannot_hide_behind_first_heading_success(self):
        c=case();f=copy.deepcopy(c["events"][3]);f.update(type="focusout",ms=16,activeHeading=False)
        c["events"].insert(-1,f);c["events"][-1]["activeHeading"]=False
        r=evaluate(c);self.assertFalse(r["pass"]);self.assertEqual(r["first_loss"]["type"],"focusout")
    def test_missing_actual_autofocus_signal_not_passed(self):
        c=case();c["events"].pop(4);self.assertFalse(evaluate(c)["pass"])
    def test_old_autofocus_before_heading_separate(self):
        c=case();c["events"][3],c["events"][4]=c["events"][4],c["events"][3];c["events"][3]["ms"]=4;c["events"][4]["ms"]=9
        r=evaluate(c);self.assertTrue(r["pass"]);self.assertFalse(r["heading_before_old_autofocus"])
    def test_later_intent_and_wrong_destination_fail(self):
        c=case();f=copy.deepcopy(c["events"][4]);f.update(type="pointerdown",ms=18,trusted=True)
        c["events"].insert(-1,f);self.assertFalse(evaluate(c)["checks"]["untouched"])
        d=case();d["events"][-1]["route"]="wrong";self.assertFalse(evaluate(d)["pass"])
    def test_invalid_incomplete_window(self):
        c=case();c["events"][-1]["ms"]=249
        with self.assertRaises(ValueError):evaluate(c)
