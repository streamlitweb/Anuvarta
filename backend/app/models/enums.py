class Gender:
    MALE = "male"
    FEMALE = "female"
    NON_BINARY = "non_binary"
    OTHER = "other"

    ALL = [MALE, FEMALE, NON_BINARY, OTHER]


class PreferredGender:
    MALE = "male"
    FEMALE = "female"
    NON_BINARY = "non_binary"
    ANY = "any"

    ALL = [MALE, FEMALE, NON_BINARY, ANY]


class RelationshipIntent:
    FRIENDSHIP = "friendship"
    DATING = "dating"
    LIFE_PARTNER = "life_partner"
    PROFESSIONAL_NETWORKING = "professional_networking"

    ALL = [FRIENDSHIP, DATING, LIFE_PARTNER, PROFESSIONAL_NETWORKING]

    # Intents considered compatible with each other for matching eligibility.
    # Kept simple/explicit rather than a generic "compatibility matrix" abstraction.
    COMPATIBLE_PAIRS = {
        FRIENDSHIP: {FRIENDSHIP},
        DATING: {DATING, LIFE_PARTNER},
        LIFE_PARTNER: {DATING, LIFE_PARTNER},
        PROFESSIONAL_NETWORKING: {PROFESSIONAL_NETWORKING},
    }

    @classmethod
    def is_compatible(cls, intent_a: str, intent_b: str) -> bool:
        return intent_b in cls.COMPATIBLE_PAIRS.get(intent_a, set())


class ConnectionRequestStatus:
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    CANCELLED = "cancelled"

    ALL = [PENDING, ACCEPTED, DECLINED, CANCELLED]


class ProfileStatus:
    INCOMPLETE = "incomplete"
    ACTIVE = "active"
    SUSPENDED = "suspended"

    ALL = [INCOMPLETE, ACTIVE, SUSPENDED]


class TrustLevel:
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    ALL = [LOW, MEDIUM, HIGH]
