import sqlite3
 
class Database:
    def __init__(self):
        try:
            self.con = sqlite3.connect('todo.db')
            self.cursor = self.con.cursor()
            self.create_task_table()
            self.create_project_table()
            self.create_user_table()
            self.creat_session_table()
        except sqlite3.Error as e:
            print(f"Error connecting to database: {e}")
    def creat_session_table(self):
        """créasion de table de session"""
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS session (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    userId INTEGER UNIQUE
                )
            """)
            self.con.commit()
        except sqlite3.Error as e:
            print(f"Error creating table: {e}")
    def get_session(self):
        """Get sessions"""
        try:
            sessions = self.cursor.execute("SELECT userid FROM session ").fetchall()
            if (sessions):
                return sessions[-1][0]
            else :
                return None
        except sqlite3.Error as e:
            print(f"Error getting session: {e}")
            return []
    def get_userInfo(self,user_id):
        try:
            # GETTING The user info bu user id
            userinfo = self.cursor.execute("SELECT fullname, username, email FROM users WHERE id = ?", (user_id,)).fetchall()
            return userinfo[-1]
        except sqlite3.Error as e:
            print(f"Error getttin user info: {e}")
        return None
    def create_session(self, user_id):
        print(type(user_id))
        """Create a session"""
        try:
            self.cursor.execute("INSERT INTO session (userId) VALUES ( ? )", (user_id,))
            self.con.commit()
        except sqlite3.Error as e:
            print(f"Error creating session: {e}")
            return None
    def delete_session(self,user_id):
        """delete a session"""
        try:
            self.cursor.execute("DELETE FROM session WHERE userId=?", (user_id,))
            self.con.commit()
        except sqlite3.Error as e:
            print(f"Error deleting session: {e}")
    def create_user_table(self):
        """Création des tables utilisateurs et tâches"""
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    fullname TEXT,
                    email TEXT,
                    password TEXT NOT NULL
                )
            """)
            self.con.commit()
        except sqlite3.Error as e:
            print(f"Error creating table: {e}")

    def register_user(self, username, password,fullname,email):
        """Inscription d'un utilisateur"""
        try:
            if len(username)==0 or len(password)==0:
                return False
            existing_user = self.cursor.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()

            if existing_user:
                return False  # Nom d'utilisateur déjà pris

            self.cursor.execute("INSERT INTO users (username, password,fullname,email) VALUES (?, ?, ?, ?)", (username, password,fullname,email))
            self.con.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error registering user: {e}")
            return False

    def login_user(self, username, password):
        """Vérifie les identifiants de l'utilisateur"""
        try:
            self.cursor.execute("SELECT id FROM users WHERE username=? AND password=?", (username, password))
            user = self.cursor.fetchone()
            return user[0] if user else None
        except sqlite3.Error as e:
            print(f"Error logging in user: {e}")
            return None

    def create_task_table(self):
        """Create tasks table without deleting existing data"""
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks(
                    id INTEGER PRIMARY KEY AUTOINCREMENT, 
                    task TEXT NOT NULL, 
                    due_date TEXT, 
                    completed BOOLEAN NOT NULL CHECK (completed IN (0, 1)), 
                    user_id INTEGER NOT NULL,
                    day TEXT,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)
            self.con.commit()
        except sqlite3.Error as e:
            print(f"Error creating tasks table: {e}")
    def create_priority_table(self):
        """"creation d'un table priority"""
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS priority(
                    id INTEGER PRIMARY KEY AUTOINCREMENT, 
                    priority TEXT, 

                )
            """)
            self.con.commit()
        except sqlite3.Error as e:
            print(f"Error creating projects table: {e}")

    def create_project_table(self):
        """Create projects table without deleting existing data"""
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS projects(
                    id INTEGER PRIMARY KEY AUTOINCREMENT, 
                    task TEXT NOT NULL, 
                    start_date TEXT,
                    due_date TEXT, 
                    priority INTEGER NOT NULL,
                    completed BOOLEAN NOT NULL CHECK (completed IN (0, 1)), 
                    user_id INTEGER NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY(priority) REFERENCES priority(id) ON DELETE CASCADE
                )
            """)
            self.con.commit()
        except sqlite3.Error as e:
            print(f"Error creating projects table: {e}")

    def create_task(self, user_id, task, due_date=None,day=None):
        """Create a task"""
        try:
            self.cursor.execute("INSERT INTO tasks(task, due_date, completed, user_id,day) VALUES(?, ?, ?, ?,?)", (task, due_date, 0, user_id,day))
            self.con.commit()

            # GETTING THE LAST ENTERED ITEM SO WE CAN ADD IT TO THE TASK LIST
            created_task = self.cursor.execute("SELECT id, task, due_date,day FROM tasks WHERE task = ? AND completed = 0 AND user_id = ?", (task, user_id)).fetchall()
            return created_task[-1]
        except sqlite3.Error as e:
            print(f"Error creating task: {e}")
            return None
    def edit_task(self,task_id,task,due_date):
        """edit task"""
        try:
            self.cursor.execute("""UPDATE tasks SET task= ? ,
                                                  due_date =?
                                                  where id=? """,(task,due_date,task_id))
            self.con.commit()
        except sqlite3.Error as e:
            print(f"Error creating task: {e}")
            return None
    def create_project(self, user_id,task, start_date=None,due_date=None,priority=None):
        """Create a task"""
        try:
            self.cursor.execute("INSERT INTO projects(task ,start_date, due_date, priority, completed, user_id) VALUES(?, ?, ?, ?, ?, ?)", (task, start_date,due_date,priority, 0, user_id))
            self.con.commit()
            print(priority)

            # GETTING THE LAST ENTERED ITEM SO WE CAN ADD IT TO THE TASK LIST
            
            created_project = self.cursor.execute("SELECT id, task,start_date,due_date,priority FROM projects WHERE task = ? AND completed = 0 AND user_id = ?", (task, user_id)).fetchall()
            print('project created')
            return created_project[-1]
        except sqlite3.Error as e:
            print(f"Error creating project: {e}")
            return None

    def get_tasks(self, user_id):
        """Get tasks for a specific user"""
        try:
            uncomplete_tasks = self.cursor.execute("SELECT id, task, due_date,day FROM tasks WHERE completed = 0 AND user_id = ?", (user_id,)).fetchall()
            completed_tasks = self.cursor.execute("SELECT id, task, due_date,day FROM tasks WHERE completed = 1 AND user_id = ?", (user_id,)).fetchall()
            return completed_tasks, uncomplete_tasks
        except sqlite3.Error as e:
            print(f"Error getting tasks: {e}")
            return [], []

    def get_projects(self, user_id):
        """Get projects for a specific user"""
        try:
            uncomplete_projects = self.cursor.execute("SELECT id, task, start_date, due_date , priority FROM projects WHERE completed = 0 AND user_id = ?", (user_id,)).fetchall()
            completed_projects = self.cursor.execute("SELECT id, task, start_date, due_date , priority FROM projects WHERE completed = 1 AND user_id = ?", (user_id,)).fetchall()
            return completed_projects, uncomplete_projects
        except sqlite3.Error as e:
            print(f"Error getting projects: {e}")
            return [], []
    def get_project_by_id(self,user_id,project_id):
        """get a project by id"""
        try:
            project=self.cursor.execute("""SELECT * FROM projects WHERE 1=1 
                                        and user_id = ? 
                                        and id = ?
                                        """, (user_id,project_id)).fetchall()
            return project[0]
        except sqlite3.Error as e:
            print(f"Error getting projects: {e}")
            return []
    def mark_task_as_complete(self, taskid):
        """Marking tasks as complete"""
        try:
            self.cursor.execute("UPDATE tasks SET completed=1 WHERE id=?", (taskid,))
            self.con.commit()
        except sqlite3.Error as e:
            print(f"Error marking task as complete: {e}")

    def mark_project_as_complete(self, taskid):
        """Marking tasks as complete"""
        try:
            self.cursor.execute("UPDATE projects SET completed=1 WHERE id=?", (taskid,))
            self.con.commit()
        except sqlite3.Error as e:
            print(f"Error marking project as complete: {e}")

    def mark_task_as_incomplete(self, taskid):
        """Mark task as uncomplete"""
        try:
            self.cursor.execute("UPDATE tasks SET completed=0 WHERE id=?", (taskid,))
            self.con.commit()

            # return the text of the task
            task_text = self.cursor.execute("SELECT task FROM tasks WHERE id=?", (taskid,)).fetchall()
            return task_text[0][0]
        except sqlite3.Error as e:
            print(f"Error marking task as incomplete: {e}")
            return None

    def mark_project_as_incomplete(self, taskid):
        """Mark task as uncomplete"""
        try:
            self.cursor.execute("UPDATE projects SET completed=0 WHERE id=?", (taskid,))
            self.con.commit()

            # return the text of the task
            task_text = self.cursor.execute("SELECT task FROM projects WHERE id=?", (taskid,)).fetchall()
            return task_text[0][0]
        except sqlite3.Error as e:
            print(f"Error marking project as incomplete: {e}")
            return None

    def delete_task(self, taskid):
        """Delete a task"""
        try:
            self.cursor.execute("DELETE FROM tasks WHERE id=?", (taskid,))
            self.con.commit()
        except sqlite3.Error as e:
            print(f"Error deleting task: {e}")

    def delete_project(self, taskid):
        """Delete a task"""
        try:
            self.cursor.execute("DELETE FROM projects WHERE id=?", (taskid,))
            self.con.commit()
        except sqlite3.Error as e:
            print(f"Error deleting project: {e}")

    def close_db_connection(self):
        try:
            self.con.close()
        except sqlite3.Error as e:
            print(f"Error closing database connection: {e}")
   