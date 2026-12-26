from datetime import date
from typing import Literal

from pydantic import BaseModel

# Student progress on a topic. One definition, reused by TopicMeta and by the
# status writer, so the list of valid values lives in exactly one place.
TopicStatus = Literal['pending', 'in_progress', 'completed', 'review']

# How much help a project lesson gives. Optional: general courses and content generated
# before this field existed do not have it.
GuidanceLevel = Literal['guided', 'scaffolded', 'independent']


class TopicMeta(BaseModel):
    id: str
    status: TopicStatus = 'pending'
    perceived_difficulty: Literal['easy', 'ok', 'hard'] | None = None
    weak_points: list[str] = []
    last_reviewed: date | None = None
    guidance: GuidanceLevel | None = None


class Subtopic(BaseModel):
    id: str
    title: str
    description: str
    completed: bool = False


class Topic(BaseModel):
    meta: TopicMeta
    title: str
    subtopics: list[Subtopic]


class Module(BaseModel):
    title: str
    description: str
    topics: list[Topic]


class Course(BaseModel):
    course: str
    slug: str
    created: date
    depth: Literal['quick', 'standard', 'deep']
    level: str
    goal: str
    language: str
    overview: str
    modules: list[Module]


class Lesson(BaseModel):
    course: str
    topic: str
    title: str
    generated: date
    covers: list[str]
    guidance: GuidanceLevel | None = None
    content: str


class ExerciseSet(BaseModel):
    course: str
    topic: str
    generated: date
    difficulty_target: int
    content: str


class Attempt(BaseModel):
    course: str
    topic: str
    attempt: int
    date: date
    score: str
    result: Literal['good', 'mixed', 'weak']
    weak_points: list[str] = []
    content: str


class CourseBundle(BaseModel):
    """Everything the vault holds for one course: curriculum plus generated content."""

    course: Course
    lessons: list[Lesson] = []
    exercise_sets: list[ExerciseSet] = []
    attempts: list[Attempt] = []
