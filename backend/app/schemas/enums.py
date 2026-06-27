from enum import Enum


class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class Role(str, Enum):
    admin = "admin"
    member = "member"
