"""
FSM States for Serebro Telegram Bot
"""
from aiogram.fsm.state import State, StatesGroup

class UploadStates(StatesGroup):
    """States for media upload process"""
    
    # Waiting for media files (photos/videos)
    waiting_for_media = State()
    
    # Waiting for salon selection
    waiting_for_salon = State()

    # Waiting for master category selection
    waiting_for_master_category = State()
    
    # Waiting for user name input
    waiting_for_name = State()
    
    # Confirming upload before sending
    confirming_upload = State()

class AdminStates(StatesGroup):
    """States for admin operations"""
    
    # Broadcasting message to all users
    broadcasting = State()
    
    # Setting scores in manual mode
    setting_scores = State()

# State data keys for FSM context
class StateData:
    """Keys for storing data in FSM context"""
    
    # Media data
    PHOTOS = "photos"
    VIDEOS = "videos"
    PHOTO_COUNT = "photo_count"
    VIDEO_COUNT = "video_count"
    
    # User data
    SALON = "salon"
    MASTER_CATEGORY = "master_category"
    USER_NAME = "user_name"
    USER_ID = "user_id"
    UPLOAD_DATE = "upload_date"
    
    # Admin data
    BROADCAST_MESSAGE = "broadcast_message"
    TARGET_USERS = "target_users"
    
    # Upload process
    MEDIA_GROUP_ID = "media_group_id"
    COLLECTED_MEDIA = "collected_media"
    MEDIA_TIMEOUT = "media_timeout"

# Timeout settings for states
class StateTimeouts:
    """Timeout settings for different states"""
    
    # How long to wait for user input (in seconds)
    MEDIA_UPLOAD = 300      # 5 minutes for media upload
    SALON_SELECTION = 180   # 3 minutes for salon selection  
    NAME_INPUT = 120        # 2 minutes for name input
    CONFIRMATION = 60       # 1 minute for confirmation
    
    # How long to collect media group items
    MEDIA_GROUP_COLLECTION = 5  # 5 seconds to collect all items in album

# Helper functions for state management
def get_user_state_key(user_id: int) -> str:
    """Generate unique state key for user"""
    return f"user_state_{user_id}"

def get_media_group_key(media_group_id: str) -> str:
    """Generate key for media group collection"""
    return f"media_group_{media_group_id}"

# State transition rules
class StateTransitions:
    """Define allowed state transitions"""
    
    ALLOWED_TRANSITIONS = {
        None: [UploadStates.waiting_for_media],
        UploadStates.waiting_for_media: [
            UploadStates.waiting_for_salon,
            None  # Cancel
        ],
        UploadStates.waiting_for_salon: [
            UploadStates.waiting_for_master_category,
            UploadStates.waiting_for_media  # Back
        ],
        UploadStates.waiting_for_master_category: [
            UploadStates.waiting_for_name,
            UploadStates.waiting_for_salon  # Back
        ],
        UploadStates.waiting_for_name: [
            UploadStates.confirming_upload,
            UploadStates.waiting_for_master_category  # Back
        ],
        UploadStates.confirming_upload: [
            None,  # Complete upload
            UploadStates.waiting_for_name,  # Back to edit name
            UploadStates.waiting_for_master_category,  # Back to edit category
            UploadStates.waiting_for_salon  # Back to edit salon
        ]
    }
    
    @classmethod
    def can_transition(cls, from_state: State, to_state: State) -> bool:
        """Check if state transition is allowed"""
        return to_state in cls.ALLOWED_TRANSITIONS.get(from_state, [])

# Export states and helpers
__all__ = [
    "UploadStates",
    "AdminStates", 
    "StateData",
    "StateTimeouts",
    "StateTransitions",
    "get_user_state_key",
    "get_media_group_key"
]
