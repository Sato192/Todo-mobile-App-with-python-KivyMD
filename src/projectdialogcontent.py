
from kivymd.uix.boxlayout import MDBoxLayout
from datetime import datetime
from kivymd.uix.pickers import MDDatePicker
from kivymd.uix.expansionpanel import MDExpansionPanel, MDExpansionPanelThreeLine

class Content(MDBoxLayout):
    """"""
    

class ProjectDialogContent(MDBoxLayout):
    """OPENS A DIALOG BOX THAT GETS THE TASK FROM THE USER"""
    def __init__(self, **kwargs):
        self.priority="Haut"
        super().__init__(**kwargs)
        self.date_dialog=None
        self.due_dialog=None
        self.ids.date_text.text = str(datetime.now().strftime('%d-%m-%Y'))
        self.ids.due_text.text = str(datetime.now().strftime('%d-%m-%Y'))
        self.expansionPanelTreeLine=MDExpansionPanelThreeLine(
                        text="Selecter une priority",
                    )
        self.expansionpanel=MDExpansionPanel(
                    content=Content(),
                    panel_cls=self.expansionPanelTreeLine
                )
        self.expansionpanel.bind(on_save=self.set_priority)
        self.ids.box.add_widget(self.expansionpanel)

    
    def show_date_picker(self):
        """Opens the date picker"""
        if not self.date_dialog:
            self.date_dialog = MDDatePicker()
            self.date_dialog.bind(on_save=self.on_save)
        self.date_dialog.open()
    def show_due_date_picker(self):
        """opens the due date picker"""
        if not self.due_dialog:
            self.due_dialog= MDDatePicker()
            self.due_dialog.bind(on_save=self.on_save_due)
        self.due_dialog.open()
        
    def on_save(self, instance, value, date_range):
        """This functions gets the date from the date picker and converts its it a
        more friendly form then changes the date label on the dialog to that"""

        date = value.strftime('%d-%m-%Y')
        self.ids.date_text.text = str(date)
    def on_save_due(self, instance, value, date_range):
        """This functions gets the date from the date picker and converts its it a
        more friendly form then changes the date label on the dialog to that"""

        date = value.strftime('%d-%m-%Y')
        self.ids.due_text.text = str(date)
    def set_priority(self,priority):
        self.expansionPanelTreeLine.state='normal'
        self.ids.priority.text=priority
        self.priority=priority
