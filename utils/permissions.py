from fastapi import Depends, HTTPException
from .auth import get_current_user

ROLE_PERMISSIONS = {
    
    "admin": [
        "add_book", "delete_book", "view_all_books",
        "view_users", "delete_user", "view_stats",

        "issue", "return_book","send_message",
        "view_history", "view_user_books",
        "manage_issue","verify_payment","chatbot",

        "view_all_reviews", "delete_review",

        "manage_subscription", "view_issues",

        "view_reports","view_behavior","view_messages",
        "view_recommendation","view_activity",

        "generate_qr", "view_books","view_search"
    ],

    "librarian": [
        "add_book", "view_all_books","send_message",

        "issue", "return_book","view_messages",
        "view_history", "view_user_books",
        "manage_issue","view_activity",

        "view_books", "view_stats","chatbot",

        "view_reports", "view_issues","view_search",

        "generate_qr","view_behavior",
        "view_recommendation"
    ],

    "student": [
        "view_books", "return_book","view_mentor",
        "view_history", "swap_reject",

        "add_review", "swap_request","chatbot",

        "upload_pdf", "swap_approve","read_book",

        "get_subscription","add_favorite",
        "view_favorite","remove_favorite",

        "track_behavior","view_recommendation","view_search",

        "pay_fine","view_activity","give_feedback"
    ],

    "guest": [
        "view_books"
    ]
}

def check_permission(permission: str):
    def checker(current_user = Depends(get_current_user)):
        if permission not in ROLE_PERMISSIONS.get(current_user.role, []):
            raise HTTPException(status_code=403, detail="Permission denied")
        return current_user
    return checker