from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum as PyEnum
from typing import List, Optional

from sqlalchemy import Index, UniqueConstraint
from sqlalchemy.types import Numeric
from sqlmodel import Field, Relationship, SQLModel


# -----------------------------
# ENUMS
# -----------------------------
class UserRole(str, PyEnum):
    admin = "admin"
    teacher = "teacher"
    parent = "parent"
    student = "student"


class ClassRole(str, PyEnum):
    teacher = "teacher"
    student = "student"
    parent = "parent"


class ResponderKind(str, PyEnum):
    ai = "ai"
    human = "human"


class FeedbackTarget(str, PyEnum):
    question = "question"
    attempt = "attempt"
    assignment = "assignment"
    app = "app"
    qa = "qa"


class EventSeverity(str, PyEnum):
    info = "info"
    warn = "warn"
    error = "error"


class ExamBoard(str, PyEnum):
    AQA = "AQA"
    OCR = "OCR"
    EDEXCEL = "EDEXCEL"  # keep uppercase for easy .upper() matching


class QuestionUse(str, PyEnum):
    paper = "paper"
    topic = "topic"
    both = "both"


# -----------------------------
# HELPERS
# -----------------------------
def utcnow() -> datetime:
    return datetime.now(timezone.utc)


# -----------------------------
# SCHOOL
# -----------------------------
class School(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    timezone: Optional[str] = None
    external_id: Optional[str] = None

    users: List["User"] = Relationship(back_populates="school")
    classes: List["Classroom"] = Relationship(back_populates="school")


# -----------------------------
# USER
# -----------------------------
class User(SQLModel, table=True):
    __table_args__ = (Index("ix_user_school_role", "school_id", "role"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True, max_length=320)
    name: str
    lang: str = "en"
    role: UserRole = Field(default=UserRole.student)
    password_hash: str
    school_id: Optional[int] = Field(default=None, foreign_key="school.id")
    is_active: bool = True
    created_at: datetime = Field(default_factory=utcnow, index=True)

    phone_number: Optional[str] = Field(default=None, index=True)
    phone_verified: bool = False
    username: Optional[str] = Field(default=None, index=True)
    avatar_url: Optional[str] = None
    prefs_json: Optional[str] = None
    email_verified: bool = False
    last_login_at: Optional[datetime] = None
    last_active_at: Optional[datetime] = None

    school: Optional["School"] = Relationship(back_populates="users")
    class_memberships: List["ClassMember"] = Relationship(back_populates="user")
    attempts: List["Attempt"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"foreign_keys": "[Attempt.user_id]"},
    )
    reviews_done: List["Attempt"] = Relationship(
        back_populates="reviewer",
        sa_relationship_kwargs={"foreign_keys": "[Attempt.reviewed_by]"},
    )
    submissions: List["Submission"] = Relationship(back_populates="student")
    qa_queries: List["QAQuery"] = Relationship(back_populates="user")
    feedback: List["Feedback"] = Relationship(back_populates="user")
    events: List["Event"] = Relationship(back_populates="user")
    qa_understandings: List["QAUnderstanding"] = Relationship(back_populates="user")


# -----------------------------
# STUDENT–GUARDIAN LINK
# -----------------------------
class StudentGuardianLink(SQLModel, table=True):
    student_user_id: int = Field(foreign_key="user.id", primary_key=True)
    guardian_user_id: int = Field(foreign_key="user.id", primary_key=True)
    relationship: Optional[str] = None
    created_at: datetime = Field(default_factory=utcnow)

    student: "User" = Relationship(
        sa_relationship_kwargs={"primaryjoin": "StudentGuardianLink.student_user_id==User.id"}
    )
    guardian: "User" = Relationship(
        sa_relationship_kwargs={"primaryjoin": "StudentGuardianLink.guardian_user_id==User.id"}
    )


# -----------------------------
# TOPICS, TAGS
# -----------------------------
class Topic(SQLModel, table=True):
    __table_args__ = (Index("ix_topic_active_key", "is_active", "key"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    key: str = Field(index=True, unique=True)
    name: str
    is_active: bool = True

    questions: List["Question"] = Relationship(back_populates="topic")


class TopicPrerequisite(SQLModel, table=True):
    topic_id: int = Field(foreign_key="topic.id", primary_key=True)
    prereq_topic_id: int = Field(foreign_key="topic.id", primary_key=True)


class Tag(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True, index=True)

    questions: List["QuestionTagLink"] = Relationship(back_populates="tag")


class QuestionTagLink(SQLModel, table=True):
    question_id: int = Field(foreign_key="question.id", primary_key=True)
    tag_id: int = Field(foreign_key="tag.id", primary_key=True)

    question: "Question" = Relationship(back_populates="tags")
    tag: "Tag" = Relationship(back_populates="questions")


# -----------------------------
# QUESTION BANK
# -----------------------------
class Question(SQLModel, table=True):
    __table_args__ = (
        UniqueConstraint("topic_id", "prompt", name="uq_question_topic_prompt"),
        Index("ix_question_topic_difficulty", "topic_id", "difficulty"),
        Index("ix_question_board_use", "board", "use"),
        Index("ix_question_board_topic", "board", "topic_id"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    topic_id: int = Field(foreign_key="topic.id")
    prompt: str
    difficulty: Optional[int] = Field(default=None)
    meta_json: Optional[str] = None

    board: ExamBoard = Field(default=ExamBoard.AQA, index=True)
    use: QuestionUse = Field(default=QuestionUse.both, index=True)
    source_filename: Optional[str] = None
    variant_key: Optional[str] = None
    created_at: datetime = Field(default_factory=utcnow, index=True)

    topic: "Topic" = Relationship(back_populates="questions")
    attempts: List["Attempt"] = Relationship(back_populates="question")
    tags: List["QuestionTagLink"] = Relationship(back_populates="question")


# -----------------------------
# MASTERY
# -----------------------------
class StudentMastery(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("user_id", "topic_id", name="uq_mastery_user_topic"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    topic_id: int = Field(foreign_key="topic.id")
    value_0_100: float = 0.0
    confidence_0_1: Optional[float] = None
    half_life_days: Optional[int] = None
    updated_at: datetime = Field(default_factory=utcnow, index=True)


class ReviewStatus(str, PyEnum):
    none = "none"
    pending = "pending"
    reviewed = "reviewed"


# -----------------------------
# ATTEMPTS
# -----------------------------
class Attempt(SQLModel, table=True):
    __table_args__ = (
        Index("ix_attempt_user_created", "user_id", "created_at"),
        UniqueConstraint("user_id", "question_id", "attempt_index", name="uq_attempt_per_index"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    question_id: int = Field(foreign_key="question.id")

    # helps progress + repeat-avoid
    topic_id: Optional[int] = Field(default=None, foreign_key="topic.id", index=True)

    answer_exact: Optional[str] = None
    answer_decimal: Optional[Decimal] = Field(default=None, sa_type=Numeric(18, 6))
    is_correct: Optional[bool] = None
    score: Optional[float] = None
    attempt_index: Optional[int] = 0
    needs_review: bool = False
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=utcnow, index=True)
    updated_at: datetime = Field(default_factory=utcnow, index=True)

    input_mode: Optional[str] = None
    work_shown: bool = False
    work_json: Optional[str] = None
    origin: Optional[str] = None
    source_id: Optional[int] = None
    active_ms: Optional[int] = None
    blur_count: Optional[int] = None
    client_meta_json: Optional[str] = None
    suspect_cheat: bool = False
    explain_used: bool = False

    review_status: ReviewStatus = Field(default=ReviewStatus.none)
    review_score_delta: float = 0.0
    review_comment: Optional[str] = None
    reviewed_by: Optional[int] = Field(default=None, foreign_key="user.id")

    user: "User" = Relationship(
        back_populates="attempts",
        sa_relationship_kwargs={"foreign_keys": "[Attempt.user_id]"},
    )
    reviewer: Optional["User"] = Relationship(
        back_populates="reviews_done",
        sa_relationship_kwargs={"foreign_keys": "[Attempt.reviewed_by]"},
    )
    question: "Question" = Relationship(back_populates="attempts")

    @property
    def final_score(self) -> float:
        base = float(self.score or 0.0)
        total = base + float(self.review_score_delta or 0.0)
        return max(0.0, min(1.0, total))


# -----------------------------
# CLASSES / ASSIGNMENTS / SUBMISSIONS
# -----------------------------
class Classroom(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    school_id: Optional[int] = Field(default=None, foreign_key="school.id")
    created_at: datetime = Field(default_factory=utcnow)

    school: Optional["School"] = Relationship(back_populates="classes")
    members: List["ClassMember"] = Relationship(back_populates="classroom")
    assignments: List["Assignment"] = Relationship(back_populates="classroom")


class ClassMember(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("class_id", "user_id", name="uq_class_user"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    class_id: int = Field(foreign_key="classroom.id")
    user_id: int = Field(foreign_key="user.id")
    role_in_class: ClassRole = Field(default=ClassRole.student)
    joined_at: datetime = Field(default_factory=utcnow)

    classroom: "Classroom" = Relationship(back_populates="members")
    user: "User" = Relationship(back_populates="class_memberships")


class Assignment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    class_id: int = Field(foreign_key="classroom.id")
    title: str
    created_by_user_id: int = Field(foreign_key="user.id")
    due_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=utcnow)
    opens_at: Optional[datetime] = None
    answers_release_at: Optional[datetime] = None
    total_points: Optional[Decimal] = Field(default=None, sa_type=Numeric(18, 6))

    classroom: "Classroom" = Relationship(back_populates="assignments")
    items: List["AssignmentItem"] = Relationship(back_populates="assignment")


class AssignmentItem(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("assignment_id", "question_id", name="uq_assignment_question"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    assignment_id: int = Field(foreign_key="assignment.id")
    question_id: int = Field(foreign_key="question.id")
    points: float = 1.0
    order_index: int = 0

    assignment: "Assignment" = Relationship(back_populates="items")
    question: "Question" = Relationship()


class Submission(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("assignment_id", "student_user_id", name="uq_submission_unique"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    assignment_id: int = Field(foreign_key="assignment.id")
    student_user_id: int = Field(foreign_key="user.id")
    started_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    total_score: Optional[float] = None
    is_late: Optional[bool] = None
    lateness_ms: Optional[int] = None
    ai_assist_used: bool = False
    plagiarism_score_0_1: Optional[float] = None

    student: "User" = Relationship(back_populates="submissions")
    items: List["SubmissionItem"] = Relationship(back_populates="submission")


class SubmissionItem(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("submission_id", "assignment_item_id", name="uq_submission_item"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    submission_id: int = Field(foreign_key="submission.id")
    assignment_item_id: int = Field(foreign_key="assignmentitem.id")
    answer_exact: Optional[str] = None
    answer_decimal: Optional[Decimal] = Field(default=None, sa_type=Numeric(18, 6))
    attempt_count: int = 0
    is_correct: Optional[bool] = None
    score: Optional[float] = None
    time_spent_ms: Optional[int] = None

    submission: "Submission" = Relationship(back_populates="items")


# -----------------------------
# QA & FEEDBACK / EVENTS
# -----------------------------
class QAQuery(SQLModel, table=True):
    __table_args__ = (Index("ix_qaquery_user_created", "user_id", "created_at"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    question_text: str
    topic_hint: Optional[str] = None
    created_at: datetime = Field(default_factory=utcnow, index=True)

    user: "User" = Relationship(back_populates="qa_queries")
    answers: List["QAAnswer"] = Relationship(back_populates="query")


class QAAnswer(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    query_id: int = Field(foreign_key="qaquery.id")
    responder_kind: ResponderKind = Field(default=ResponderKind.ai)
    answer_text: str
    latency_ms: Optional[int] = None
    is_final: bool = True
    created_at: datetime = Field(default_factory=utcnow)
    model_name: Optional[str] = None
    temperature: Optional[float] = None
    tools_used_json: Optional[str] = None

    query: "QAQuery" = Relationship(back_populates="answers")
    understandings: List["QAUnderstanding"] = Relationship(back_populates="answer")


class QAUnderstanding(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("user_id", "answer_id", name="uq_understanding_user_answer"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    answer_id: int = Field(foreign_key="qaanswer.id", index=True)
    understood: bool
    note: Optional[str] = None
    created_at: datetime = Field(default_factory=utcnow, index=True)

    user: "User" = Relationship(back_populates="qa_understandings")
    answer: "QAAnswer" = Relationship(back_populates="understandings")


class Event(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: Optional[int] = Field(default=None, foreign_key="user.id")
    type: str = Field(index=True)
    payload_json: Optional[str] = None
    created_at: datetime = Field(default_factory=utcnow, index=True)
    severity: Optional[EventSeverity] = None
    route: Optional[str] = None
    latency_ms: Optional[int] = None
    correlation_id: Optional[str] = None

    user: Optional["User"] = Relationship(back_populates="events")


class Feedback(SQLModel, table=True):
    __table_args__ = (Index("ix_feedback_user_created", "user_id", "created_at"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    target_type: FeedbackTarget = Field(default=FeedbackTarget.app)
    target_id: Optional[int] = None
    rating_1_5: Optional[int] = None
    comment: Optional[str] = None
    created_at: datetime = Field(default_factory=utcnow, index=True)

    user: "User" = Relationship(back_populates="feedback")

