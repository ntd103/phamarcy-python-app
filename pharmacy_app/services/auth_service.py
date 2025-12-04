from model.user_model import UserModel

class AuthService:
    """Service for authentication and user session management"""
    
    @staticmethod
    def login(username, password):
        """
        Authenticate user.
        Args:
            username (str): Username
            password (str): Password
        Returns:
            dict: User info if successful, None otherwise
        """
        model = UserModel()
        user = model.dang_nhap(username, password)
        if user:
            return {
                "id": user[0],
                "username": user[1],
                "role": user[3],
                "nhanvien_id": user[4]
            }
        return None

    @staticmethod
    def register(username, password, role="employee", nhanvien_id=None):
        """
        Register a new user.
        Args:
            username (str): Username
            password (str): Password
            role (str): Role (admin/employee)
            nhanvien_id (int): Optional employee ID
        Returns:
            bool: True if successful, False if username exists
        """
        model = UserModel()
        # Basic validation could go here (e.g. password length)
        return model.dang_ky(username, password, role, nhanvien_id)
