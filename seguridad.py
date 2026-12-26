from datetime import datetime, timedelta, timezone
import jwt
from pwdlib import PasswordHash

# En un proyecto real esto se lee desde un archivo .env; por ahora lo dejamos aquí para practicar
SECRET_KEY = "clave-super-secreta-biblioteca-adso-2026"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Inicializamos el encriptador con el algoritmo recomendado (bcrypt)
password_hash = PasswordHash.recommended()

def encriptar_password(password_plana: str) -> str:
    """Convierte una contraseña normal en un hash irreversible."""
    return password_hash.hash(password_plana)

def verificar_password(password_plana: str, password_encriptada: str) -> bool:
    """Compara la contraseña que escribe el usuario contra el hash guardado en BD."""
    return password_hash.verify(password_plana, password_encriptada)

def crear_token_acceso(usuario_id: int) -> str:
    """Genera un JWT firmado con el ID del usuario y una fecha de vencimiento."""
    expiracion = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": str(usuario_id),  # El estándar JWT exige que 'sub' sea un texto (str)
        "exp": expiracion
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token

def verificar_token_acceso(token: str) -> int:
    """Valida la firma y vencimiento del token, y devuelve el usuario_id como entero."""
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    usuario_id = payload.get("sub")
    if usuario_id is None:
        raise jwt.InvalidTokenError("Token sin identificador de usuario")
    return int(usuario_id)


if __name__ == "__main__":
    hash_generado = encriptar_password("mi_clave_123")
    print("Hash en BD:", hash_generado)
    print("¿Coincide la clave correcta?:", verificar_password("mi_clave_123", hash_generado))

    token = crear_token_acceso(usuario_id=1)
    print("Token JWT:", token)
    print("ID recuperado del token:", verificar_token_acceso(token))
