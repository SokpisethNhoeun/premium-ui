import unittest
from inspect_dialog_pointer_policy import inspect_source
class PolicyTests(unittest.TestCase):
    def test_old(self):self.assertEqual(inspect_source("var DialogContentModal = f({disableOutsidePointerEvents:true,});var DialogContentNonModal = f({disableOutsidePointerEvents:false,});"),"retained-until-modal-content-unmount")
    def test_new(self):self.assertEqual(inspect_source("var DialogContentModal = f({disableOutsidePointerEvents: context.open,});var DialogContentNonModal = f({disableOutsidePointerEvents:false,});"),"bound-to-open-state")
    def test_nonmodal_ignored(self):self.assertEqual(inspect_source("var DialogContentModal = f({foo:1});var DialogContentNonModal = f({disableOutsidePointerEvents:false,});"),"unknown")
    def test_missing_boundaries(self):self.assertEqual(inspect_source("disableOutsidePointerEvents:true"),"unknown")
    def test_dynamic_unknown(self):self.assertEqual(inspect_source("var DialogContentModal = f({disableOutsidePointerEvents:someVariable,});var DialogContentNonModal=x"),"unknown")
    def test_duplicate_unknown(self):self.assertEqual(inspect_source("var DialogContentModal = f({disableOutsidePointerEvents:true,disableOutsidePointerEvents:context.open});var DialogContentNonModal=x"),"unknown")
if __name__=="__main__":unittest.main()
