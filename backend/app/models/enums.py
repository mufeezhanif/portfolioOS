import enum


class ProjectStatus(enum.StrEnum):
    ACTIVE = "active"
    MAINTAINED = "maintained"
    ARCHIVED = "archived"


class ContentStatus(enum.StrEnum):
    DRAFT = "draft"
    REVIEW = "review"
    PUBLISHED = "published"


class SkillCategory(enum.StrEnum):
    BACKEND = "backend"
    FRONTEND = "frontend"
    DATA = "data"
    ML = "ml"
    DEVOPS = "devops"
    OTHER = "other"


class EvidenceType(enum.StrEnum):
    PROJECT = "project"
    COMMIT = "commit"
    BLOG = "blog"


class ExperienceKind(enum.StrEnum):
    PROFESSIONAL = "professional"
    LEADERSHIP = "leadership"


class AchievementKind(enum.StrEnum):
    HACKATHON = "hackathon"
    AWARD = "award"
    CERT = "cert"


class InterviewStatus(enum.StrEnum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class ChunkSourceType(enum.StrEnum):
    CASE_STUDY = "case_study"
    BLOG = "blog"
    FAQ = "faq"
    RESUME = "resume"
    PROJECT = "project"


class ChatScope(enum.StrEnum):
    GLOBAL = "global"
    PROJECT = "project"


class LeadStage(enum.StrEnum):
    NEW = "new"
    REPLIED = "replied"
    CALL_BOOKED = "call_booked"
    PROPOSAL = "proposal"
    WON = "won"
    LOST = "lost"
