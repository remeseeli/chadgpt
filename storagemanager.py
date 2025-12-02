import json
import os
from datetime import datetime

# Gemini Vibe coded, don't ask me about it

class StorageManager:
    def __init__(self, data_dir="users"):
        self.data_dir = data_dir
        # Create the directory if it doesn't exist
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def _get_filepath(self, user_id):
        return os.path.join(self.data_dir, f"{user_id}.json")

    def load_user(self, user_id):
        """Loads a specific user's data. Creates a template if they are new."""
        filepath = self._get_filepath(user_id)
        
        if not os.path.exists(filepath):
            # Default empty profile structure
            new_profile = {
                "user_id": user_id,
                "profile": {
                    "name": "Unknown", 
                    "goals": "Not set",
                    "injuries": "None"
                },
                "workouts": []
            }
            self.save_user(user_id, new_profile)
            return new_profile
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            # Fallback if file is corrupted (return empty)
            return {"user_id": user_id, "workouts": [], "error": "file_corrupted"}

    def save_user(self, user_id, data):
        """Saves the user data to their specific JSON file."""
        filepath = self._get_filepath(user_id)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def log_workout(self, user_id, workout_summary, raw_notes):
        """
        Adds a workout to the history.
        'workout_summary' should be a structured object (AI generated).
        'raw_notes' is what the user actually typed.
        """
        data = self.load_user(user_id)
        
        entry = {
            "date": datetime.now().isoformat(),
            "summary": workout_summary,
            "raw_input": raw_notes
        }
        
        # Add to top of list (newest first)
        data['workouts'].insert(0, entry)
        
        # OPTIONAL: Keep file size small by only keeping last 50 workouts
        if len(data['workouts']) > 50:
            data['workouts'] = data['workouts'][:50]
            
        self.save_user(user_id, data)

    def get_ai_context(self, user_id):
        """
        Prepares a string to paste into the AI System Prompt.
        Only grabs the profile and the last 3 workouts to save tokens.
        """
        data = self.load_user(user_id)
        
        profile = data.get('profile', {})
        recent_workouts = data.get('workouts', [])[:3] # Get last 3 only
        
        context_string = (
            f"User Profile: Goal is {profile.get('goals')}. Injuries: {profile.get('injuries')}.\n"
            f"Recent History:\n"
        )
        
        for w in recent_workouts:
            date_str = w['date'].split('T')[0]
            context_string += f"- {date_str}: {w.get('raw_input')}\n"
            
        return context_string

# --- Usage Example ---
if __name__ == "__main__":
    db = StorageManager()
    
    # Simulate a user sending a message
    user_id = 12345
    
    # 1. Log a workout
    db.log_workout(user_id, 
                   workout_summary={"type": "Chest", "focus": "Strength"}, 
                   raw_notes="Did bench press 80kg for 5 reps, felt easy.")
    
    # 2. Get context for the AI
    context = db.get_ai_context(user_id)
    print("--- Context to send to AI ---")
    print(context)