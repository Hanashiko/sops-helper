from app.infrastructure.auth.password import hash_password, verify_password


class BcryptPasswordHasher:
    def verify(self, plain: str, hashed: str) -> bool:
        return verify_password(plain, hashed)

    def hash(self, plain: str) -> str:
        return hash_password(plain)
