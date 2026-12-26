from modelos import Libro, Usuario
class LibroNoDisponibleError(Exception):
    pass
class LimitePrestamosError(Exception):
    pass 

class GestorBiblioteca:
    def __init__(self) -> None:
        self.libros: dict[int, Libro] = {}
        self.usuarios: dict[int, Usuario] = {}

    def agregar_libro(self, libro: Libro)-> None:
        self.libros[libro.id] = libro

    def agregar_usuario(self, usuario: Usuario)-> None:
        self.usuarios[usuario.id] = usuario

    def prestar_libro(self, usuario_id: int, libro_id: int) -> None:
        if usuario_id not in self.usuarios or libro_id not in self.libros:
            raise ValueError("Usuario o libro no encontrado.")

        libro = self.libros[libro_id]
        usuario = self.usuarios[usuario_id]

        if not libro.esta_disponible():
            raise LibroNoDisponibleError("No hay copias disponibles.")
        
        if len(usuario.libros_prestados) >= 3:
            raise LimitePrestamosError("El usuario alcanzó el límite máximo de 3 libros.")
        libro.copias_disponibles -= 1
        usuario.libros_prestados.append(libro_id)

    def devolver_libro(self, usuario_id: int, libro_id: int) -> None:
        if usuario_id not in self.usuarios or libro_id  not in self.libros:
            raise ValueError("Usuario o libro no encontrado.")

        libro = self.libros[libro_id]
        usuario = self.usuarios[usuario_id]

        if not libro_id in usuario.libros_prestados:
            raise ValueError("El usuario no tiene este libro prestado.")

        usuario.libros_prestados.remove(libro_id)
        libro.copias_disponibles += 1

if __name__ == "__main__":
    gestor = GestorBiblioteca()  

libro1 = Libro(1, "Cien años de soledad", "Gabriel García Márquez", 1)
usuario1 = Usuario(1, "Juan")


gestor.agregar_libro(libro1)
gestor.agregar_usuario(usuario1)

# Primer préstamo (debe funcionar)
gestor.prestar_libro(usuario_id=1, libro_id=1)
print(f"Préstamo exitoso. Copias restantes: {libro1.copias_disponibles}")
print(f"Libros de {usuario1.nombre}: {usuario1.libros_prestados}")

gestor.devolver_libro(usuario_id=1, libro_id=1)
print(f"Regreso de libro exitoso. Copias restantes: {libro1.copias_disponibles}")
print(f"Usuario ya no cuenta con libros: {usuario1.libros_prestados}")