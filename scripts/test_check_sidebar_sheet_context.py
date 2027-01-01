import tempfile,unittest
from pathlib import Path
from check_sidebar_sheet_context import check
class ProviderTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"app.tsx"
        self.head='function App(){ function links(){return <SidebarMenuButton/>} return <>'
        self.sheet='<Sheet><SheetContent className={"mobile-menu "+owner}><nav>{links()}</nav></SheetContent></Sheet>'
    def tearDown(self):self.tmp.cleanup()
    def result(self,body):self.path.write_text(self.head+body+"</>}");return check(self.path,"mobile-menu","links")
    def test_sheet_logical_descendant(self):self.assertTrue(self.result("<SidebarProvider><Sidebar/>"+self.sheet+"</SidebarProvider>")["pass"])
    def test_sibling_sheet_rejected(self):self.assertFalse(self.result("<SidebarProvider><Sidebar/></SidebarProvider>"+self.sheet)["pass"])
    def test_wrong_marker_or_helper_not_in_sheet(self):
        for body in ["<SidebarProvider>"+self.sheet.replace("mobile-menu","other")+"</SidebarProvider>","<SidebarProvider>"+self.sheet.replace("links()","other()")+"</SidebarProvider>"]:
            with self.assertRaises(ValueError):self.result(body)
    def test_multiple_providers_needs_manual_trace(self):
        with self.assertRaises(ValueError):self.result("<SidebarProvider></SidebarProvider><SidebarProvider>"+self.sheet+"</SidebarProvider>")
    def test_plain_links_not_claimed_as_sidebar_consumer(self):
        self.head=self.head.replace("<SidebarMenuButton/>","<a>Menu</a>")
        with self.assertRaises(ValueError):self.result("<SidebarProvider>"+self.sheet+"</SidebarProvider>")
    def test_unrelated_helper_cannot_supply_consumer(self):
        self.head='function App(){ function links(){return <a>Menu</a>} function unrelated(){return <SidebarMenuButton/>} return <>'
        with self.assertRaises(ValueError):self.result("<SidebarProvider>"+self.sheet+"</SidebarProvider>")
if __name__=="__main__":unittest.main()
