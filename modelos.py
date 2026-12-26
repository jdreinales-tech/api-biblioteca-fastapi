class Libro:
    def __init__(self, id: int, titulo: str, autor: str, copias_disponibles: int):
        self.id = id
        self.titulo = titulo
        self.autor = autor
        self.copias_disponibles = copias_disponibles
    def esta_disponible(self) -> bool:
        return self.copias_disponibles > 0

class Usuario:
    def __init__(self, id: int, nombre: str, libros_prestados: list[int] | None = None) -> None:
        self.id = id
        self.nombre = nombre
        self.libros_prestados: list[int] = libros_prestados if libros_prestados is not None else []