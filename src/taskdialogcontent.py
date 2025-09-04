from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.pickers import MDTimePicker,MDDatePicker
from datetime import datetime
from database import Database
db = Database()
class TaskDialogContent(MDBoxLayout):
    """OPENS A DIALOG BOX THAT GETS THE TASK FROM THE USER"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        #self.ids.date_text.text = str(datetime.now().strftime('%A %d %B %Y, %H:%M'))
        self.ids.time_text.text= str(datetime.now().strftime('%H:%M'))
        self.ids.date_text.text= str(datetime.now().strftime('%d-%m-%Y'))
        self.date_dialog=None
        self.time_dialog=None
        self.edit=False
        self.item=None

    def show_time_picker(self):
        """Opens the date picker"""
        if not self.time_dialog:
            self.time_dialog = MDTimePicker()
            self.time_dialog.bind(on_save=self.on_save1)
        self.time_dialog.open()
    def show_date_picker(self):
        """Opens the date picker"""
        if not self.date_dialog:
            self.date_dialog = MDDatePicker()
            self.date_dialog.bind(on_save=self.on_save2)
        self.date_dialog.open()


    def on_save1(self, instance, value):
        """This functions gets the date from the date picker and converts its it a
        more friendly form then changes the date label on the dialog to that"""
        if(not self.edit):
            time = value
            self.ids.time_text.text = str(time)[:-3]
    def on_save2(self, instance, value,date_range):
        """This functions gets the date from the date picker and converts its it a
        more friendly form then changes the date label on the dialog to that"""
        if(not self.edit):
            date = value
            self.ids.date_text.text = str(date.strftime('%d-%m-%Y'))
        

    def edit_task(self):
        self.item.text=self.ids.task_text.text
        self.item.secondary_text=self.ids.time_text.text
        db.edit_task(self.item.pk,self.item.text,self.item.secondary_text)
        db.close_db_connection()
        