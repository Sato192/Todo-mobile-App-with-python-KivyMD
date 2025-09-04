from kivymd.app import MDApp
from kivymd.uix.dialog import MDDialog
from kivymd.uix.list import TwoLineAvatarIconListItem, ILeftBodyTouch, IRightBodyTouch
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.selectioncontrol import MDCheckbox
from kivy.utils import platform
from kivy.uix.screenmanager import ScreenManager, Screen
from src.projectdialogcontent import ProjectDialogContent
from src.taskdialogcontent import TaskDialogContent
from datetime import datetime
from kivymd.uix.pickers import MDDatePicker
from kivy.lang.builder import Builder
from kivy.core.window import Window
from kivymd.uix.button import MDRaisedButton
from kivymd.color_definitions import colors
from plyer import notification
from apscheduler.schedulers.background import BackgroundScheduler
from kivymd.uix.label import MDLabel
from kivy.graphics import Color, Line
import time
import threading

if platform == "android": 
    from android.permissions import request_permissions, Permission
    request_permissions([Permission.READ_EXTERNAL_STORAGE, Permission.WRITE_EXTERNAL_STORAGE])


from database import Database

# Initialize db instance
db = Database()
user_id=None
task_loaded=None
task_date=str(datetime.now().strftime('%d-%m-%Y'))
class LoginScreen(Screen):
                     
    def login(self):
        """Vérifie les identifiants et stocke l'ID de l'utilisateur"""
        username = self.ids.login_username.text.strip()
        password = self.ids.login_password.text.strip()
        if len(username)==0 or len(password)==0  :
            if len(username)==0 :
                self.ids.login_username.error=True
                self.ids.login_username.error_text="Ce champ est obligatoire."
            if len(password)==0:
                self.ids.login_password.error=True
                self.ids.login_password.error_text="Ce champ est obligatoire."
            return 
        global user_id
        user_id = db.login_user(username, password)
        if user_id:
            db.create_session(user_id)
            self.manager.current = 'tasks'
            self.ids.login_username.text=''
            self.ids.login_password.text=''
        else:
            self.ids.login_password.error=True
            self.ids.login_password.error_text="incorrect nom d'utilisatuer ."
            self.ids.login_username.error=True
            self.ids.login_username.error_text="incorrect mot de pass."
            
            
    def toggle_password(self):
        if self.ids.login_password.password:
            self.ids.login_password.password=False
        else:
            self.ids.login_password.password=True

class RegisterScreen(Screen):
    def register(self):
        """Inscription d'un utilisateur et redirection vers la connexion."""
        username = self.ids.register_username.text.strip()
        password = self.ids.register_password.text.strip()
        nom = self.ids.nom.text.strip()
        email = self.ids.email.text.strip()
        if (not len(nom) or not len(email) or not len(username) or not len(password) ):
            if (not len(nom)):
                self.ids.nom.error=True

            if (not len(email)):
                self.ids.email.error=True

            if (not len(username)):
                self.ids.register_username.error=True

            if (not len(password)):
                self.ids.register_password.error=True
            return

        if db.register_user(username, password,nom,email):
            self.manager.add_widget(LoginScreen(name='login'))
            self.manager.current = 'login'
        else :
            self.ids.register_username.error=True
            self.ids.register_username.error_text="incorrect nom déja utiliser ."
class LabelWithShadow(MDLabel):
    def init(self, **kwargs):
        super().init(**kwargs)

    def on_size(self, *args):
        # Redraw the shadow whenever the label's size changes
        self._draw_shadow()

    def _draw_shadow(self):
        self.canvas.before.clear()  # Clear previous canvas instructions
        with self.canvas.before:
            # Set shadow color (black with 50% opacity)
            Color(0, 0, 0, 0.5)  # Shadow color

            # Draw a shadow (Line with an offset from the label)
            # Create multiple lines to simulate a shadow around the text
            # Adjust the offset for shadow distance
            offset = 2
            shadow_color = (0, 0, 0, 0.3)  # A bit transparent black for shadow
            Color(*shadow_color)
            Line(rectangle=(self.x + offset, self.y - offset, self.width, self.height), width=2)





class TaskScreen(Screen):
    taksnum=0
    projectnum=0
    def __init__(self, **kw):
        super().__init__(**kw)
        self.date_dialog=None
        #self.ids.
    def on_enter(self, *args):
        
        global task_loaded
        global user_id
        if user_id and (not task_loaded) :
            try: 
                self.load_screen()
            except Exception as e:
                print(e)
    def load_screen(self):
        completed_tasks, uncomplete_tasks = db.get_tasks(user_id)
        completed_projects, uncomplete_projects = db.get_projects(user_id)
        #update the number of tasks and projet
        taksnum=len(completed_tasks)+len(uncomplete_tasks)
        projectnum=len(completed_projects)+len(uncomplete_projects)
        self.update_badge_icone(taksnum,projectnum)
        self.ids.date_label.text=task_date
        if uncomplete_tasks:
            for task in uncomplete_tasks:
                if task[3]==task_date:
                    add_task = ListItemWithCheckboxTask(pk=task[0], text=task[1], secondary_text=task[2])
                    timenow= datetime.now().strftime('%H:%M')
                    timenow= datetime.strptime(timenow, "%H:%M").time()
                    timetask=datetime.strptime(task[2], "%H:%M").time()
                    if (timenow>timetask):
                        add_task.bg_color=  colors["Red"]["100"]
                    self.ids.task_container.add_widget(add_task)

        if uncomplete_projects:
            for project in uncomplete_projects:
                add_project = ListItemWithCheckboxProject(pk=project[0], text=project[1], secondary_text=project[2])
                self.ids.project_container.add_widget(add_project)

        if completed_tasks:
            for task in completed_tasks:
                if task[3]==task_date:
                    add_task = ListItemWithCheckboxTask(pk=task[0], text='[s]' + task[1] + '[/s]', secondary_text=task[2])
                    add_task.ids.check.active = True
                    self.ids.task_container.add_widget(add_task)

        if completed_projects:
            for project in completed_projects:
                add_project = ListItemWithCheckboxProject(pk=project[0], text='[s]' + project[1] + '[/s]', secondary_text=project[2])
                add_project.ids.check.active = True
                self.ids.project_container.add_widget(add_project)
        global task_loaded
        task_loaded=True
    def deconnecter(self):
        global user_id
        global task_loaded
        db.delete_session(user_id)
        self.manager.current = 'login'
        user_id=None
        task_loaded=None
        self.ids.task_container.clear_widgets()  
        self.ids.project_container.clear_widgets() 
        
    def update_badge_icone(self,tasknum,projectnum):
        tasknum=10 if tasknum>10 else tasknum
        tasknum=0 if tasknum<0 else tasknum
        projectnum=10 if projectnum>10 else projectnum
        projectnum=0 if projectnum<0 else projectnum
        self.ids.project_navigation.badge_icon="numeric-"+str(projectnum)
        self.ids.task_navigation.badge_icon="numeric-"+str(tasknum)
    def send_notification(self):
        notification.notify(
            title="Hello from Kivy!",
            message="This is a test notification.",
            timeout=5  # Notification duration (ignored on some Android versions)
        )
    def show_calendar(self):
        """show date picker"""
        if not self.date_dialog:
            self.date_dialog = MDDatePicker()
            self.date_dialog.bind(on_save=self.on_save)
        self.date_dialog.open()
        
    def on_save(self, instance, value, date_range):
        global task_date
        date = value.strftime('%d-%m-%Y')
        task_date = str(date)
        self.ids.date_label.text=date
        self.ids.task_container.clear_widgets()
        self.load_screen()

        
class TaskDetailsScreen(Screen):
    pass
class ProjectDetailsScreen(Screen):
    pass
class AccountIformation(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.user_fullname=''
        self.user_username=''
        self.user_email=''
    def on_enter(self, *args):
        
        userinfo=db.get_userInfo(user_id)
        self.ids.fullname.text=f"FullName: {userinfo[0]}"
        self.ids.username.text=f"UserName: {userinfo[1]}"
        self.ids.email.text=f"Email : {userinfo[2]}"

class ListItemWithCheckboxTask(TwoLineAvatarIconListItem):
    '''Custom list item'''

    def __init__(self, pk=None, **kwargs):
        super().__init__(**kwargs)
        # state a pk which we shall use link the list items with the database primary keys
        self.pk = pk
        self.dialog=None

    def mark(self, check, the_list_item):
        '''mark the task as complete or incomplete'''
        if check.active == True:
            the_list_item.text = '[s]'+the_list_item.text+'[/s]'
            db.mark_task_as_complete(the_list_item.pk)# here
        else:
            the_list_item.text = str(db.mark_task_as_incomplete(the_list_item.pk))# Here

    def delete_item(self, the_list_item):
        '''Delete the task'''
        if not self.dialog:
            self.dialog = MDDialog(
                title="Confirmer la suppression",
                text="Êtes-vous sûr de vouloir supprimer cet élément ?",
                type="custom",
                elevation=0,
                size_hint=(0.8, 0.4),
                buttons=[
                    MDRaisedButton(
                        text="Non", 
                        on_release=self.close_dialog
                    ),
                    MDRaisedButton(
                        text="Oui", 
                        on_release=lambda x: self.confirm_delete(the_list_item)
                    ),
                ],
            )
        self.dialog.open()

    def close_dialog(self, instance):
        '''Close the dialog without doing anything'''
        self.dialog.dismiss()
    def confirm_delete(self, the_list_item):
        self.dialog.dismiss()
        self.parent.remove_widget(the_list_item)
        db.delete_task(the_list_item.pk)# Here
    def edit_item(self,the_list_item):
        app.show_task_dialog(the_list_item)
      
        
    
class ListItemWithCheckboxProject(TwoLineAvatarIconListItem):
    '''Custom list item'''

    def __init__(self, pk=None, **kwargs):
        super().__init__(**kwargs)
        # state a pk which we shall use link the list items with the database primary keys
        self.pk = pk
        self.dialog=None


    def mark(self, check, the_list_item):
        '''mark the task as complete or incomplete'''
        if check.active == True:
            the_list_item.text = '[s]'+the_list_item.text+'[/s]'
            db.mark_project_as_complete(the_list_item.pk)# here
        else:
            the_list_item.text = str(db.mark_project_as_incomplete(the_list_item.pk))# Here

    def delete_item(self, the_list_item):
        '''Delete the task'''
        if not self.dialog:
            self.dialog = MDDialog(
                title="Confirmer la suppression",
                text="Êtes-vous sûr de vouloir supprimer cet élément ?",
                type="custom",
                elevation=0,
                size_hint=(0.8, 0.4),
                buttons=[
                    MDRaisedButton(
                        text="Non", 
                        on_release=self.close_dialog
                    ),
                    MDRaisedButton(
                        text="Oui", 
                        on_release=lambda x: self.confirm_delete(the_list_item)
                    ),
                ],
            )
        self.dialog.open()

    def close_dialog(self, instance):
        '''Close the dialog without doing anything'''
        self.dialog.dismiss()
    def confirm_delete(self, the_list_item):
        self.dialog.dismiss()
        self.parent.remove_widget(the_list_item)
        db.delete_task(the_list_item.pk)# Here
    def edit_item(self,the_list_item):
        app.show_project_dialog(the_list_item)
    
        

class LeftCheckbox(ILeftBodyTouch, MDCheckbox):
    '''Custom left container'''

class RightContainer(IRightBodyTouch,MDBoxLayout):
    """custom right container"""

class MainApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.user_fullname = "John Doe"
        self.user_email = "johndoe@example.com"
        self.user_username = "johndoe123"
    def build(self):
        # Setting theme to my favorite theme
        """Construit l'application avec le gestionnaire d'écrans."""
        self.theme_cls.primary_palette = "DeepPurple"
        sm = ScreenManager()
        id=db.get_session()
        global user_id
        user_id=id
        if(not user_id):
            sm.add_widget(LoginScreen(name='login'))
            sm.add_widget(RegisterScreen(name='register'))
            sm.add_widget(TaskScreen(name='tasks'))
            sm.add_widget(TaskDetailsScreen(name='tasks_details'))
            sm.add_widget(ProjectDetailsScreen(name='project_details'))
            sm.add_widget(AccountIformation(name='account'))
        else :
            sm.add_widget(TaskScreen(name='tasks'))
            sm.add_widget(TaskDetailsScreen(name='tasks_details'))
            sm.add_widget(ProjectDetailsScreen(name='project_details'))
            sm.add_widget(LoginScreen(name='login'))
            sm.add_widget(RegisterScreen(name='register')) 
            sm.add_widget(AccountIformation(name='account'))
        self.task_list_dialog=None
        self.project_list_dialog=None
        self.load_all_kv_files()
        self.scheduler = BackgroundScheduler()
        self.scheduler.start()
        threading.Thread(target=self.check_due_tasks, daemon=True).start()
        return sm
        
    def load_all_kv_files(self):
        Builder.load_file('src/projectdialogcontent.kv')
        Builder.load_file('src/taskdialogcontent.kv')
    def show_task_dialog(self,*args):
        if not self.task_list_dialog:
            self.task_list_dialog = MDDialog(
                title="Ajouter une tâche",
                type="custom",
                content_cls=TaskDialogContent(),
            )
            
        if len(args)==0:
            self.task_list_dialog.title='Ajouter une tâche'
            self.task_list_dialog.content_cls.edit=False
            self.task_list_dialog.content_cls.ids.task_text.text=''
            self.task_list_dialog.content_cls.ids.save_button.text="Ajouter"
        else:
            self.task_list_dialog.title='Éditer une tâche'
            self.task_list_dialog.content_cls.ids.time_text.text=args[0].secondary_text
            self.task_list_dialog.content_cls.ids.task_text.text=args[0].text
            self.task_list_dialog.content_cls.edit=True
            self.task_list_dialog.content_cls.item=args[0]
            self.task_list_dialog.content_cls.ids.save_button.text="Éditer"
        self.task_list_dialog.open()
    def show_project_dialog(self,*args):
        if not self.project_list_dialog:
            self.project_list_dialog = MDDialog(
                title="Create a Project",
                type="custom",
                content_cls=ProjectDialogContent(),
            )
        if len(args)==0:
            self.project_list_dialog.title='Ajouter une Project'
            self.project_list_dialog.content_cls.edit=False
            self.project_list_dialog.content_cls.ids.task_text.text=''
            self.project_list_dialog.content_cls.ids.save_button.text="Ajouter"
        else:
            project=db.get_project_by_id(user_id,args[0].pk)
            self.project_list_dialog.title='Éditer une Project'
            self.project_list_dialog.content_cls.ids.task_text.text=project[1]
            self.project_list_dialog.content_cls.ids.date_text.text=project[2]
            self.project_list_dialog.content_cls.ids.due_text.text=project[3]
            self.project_list_dialog.content_cls.ids.priority.text=project[4]
            self.project_list_dialog.content_cls.edit=True
            self.project_list_dialog.content_cls.item=args[0]
            self.project_list_dialog.content_cls.ids.save_button.text="Éditer"

        self.project_list_dialog.open()

    def close_dialog(self, *args):
        if self.task_list_dialog:
            self.task_list_dialog.dismiss()
        if self.project_list_dialog:
            self.project_list_dialog.dismiss()
      
              

    def add_task(self, task,task_time, day):
        """Add task for the logged-in user"""
        created_task = db.create_task(user_id, task.text, task_time,day)
        if task_date==day:
            added_task=ListItemWithCheckboxTask(pk=created_task[0],text= created_task[1], secondary_text=created_task[2])
            self.root.get_screen('tasks').ids.task_container.add_widget(added_task)
            timenow= datetime.now().strftime('%H:%M')
            timenow= datetime.strptime(timenow, "%H:%M").time()
            timetask=datetime.strptime(created_task[2], "%H:%M").time()
            if (timenow>timetask):
                added_task.bg_color=  colors["Red"]["100"]
        task.text = ''
            
        
    def add_project(self, project, project_date,project_due,priority):
        """Add project for the logged-in user"""
        created_project = db.create_project(user_id,  project.text, project_date,project_due,priority)
        self.root.get_screen('tasks').ids.project_container.add_widget(ListItemWithCheckboxProject(pk=created_project[0], text=created_project[1], secondary_text=created_project[2]))
        project.text = ''
        
        
        
    def show_details_tasks(self,text, secondary_text):
        self.root.current = "tasks_details"
        self.root.get_screen("tasks_details").ids.task_title.text = text
        self.root.get_screen("tasks_details").ids.task_details.text = secondary_text
        
        
        
    def show_details_projetcs(self,projet_id):
        project=db.get_project_by_id(user_id,projet_id)
        name=project[1]
        start_date=project[2]
        due_date=project[3]
        priority=project[4]
        completed="Complété " if project[5] else "non terminé"
        self.root.current = "project_details"
        self.root.get_screen("project_details").ids.project_title.text=name
        self.root.get_screen("project_details").ids.project_start.text=start_date
        self.root.get_screen("project_details").ids.project_due.text=due_date
        self.root.get_screen("project_details").ids.priority.text=priority
        self.root.get_screen("project_details").ids.completed.text=completed
    def check_due_tasks(self):
        """Check if any task is due and send a notification"""
        while True:
            nowDate = datetime.now().strftime('%d-%m-%Y')
            nowTime= datetime.now().strftime('%H:%M')
            thread_db=Database()
            tasks = thread_db.get_tasks(user_id)[1]
            for task in tasks:
                if task:
                    if nowTime == task[2] and nowDate == task[3]:
                        print("ss")
                        self.send_notification(task)
            time.sleep(30)  # Check every 30 seconds
            thread_db.close_db_connection()
    def send_notification(self, task):
            """Il y'a une tâche aujourd'hui"""
            notification.notify(
                title="Tâche à accomplir!",
                message=f"Tâche: {task[1]}",
                timeout=5
            )    
    def show_account(self):
        print("account showing")
        self.root.current = "account"
        

if __name__ == '__main__':
    app = MainApp()
    app.run()
