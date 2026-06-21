from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, func
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

engine = create_engine(
    "postgresql+psycopg://postgres:1234@localhost/my_library",
    echo=True
)

print(engine)

Base = declarative_base()

class Author(Base):
    __tablename__ = "authors"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    birth_year = Column(Integer)

    books = relationship("Book", back_populates="author")

    def __repr__(self):
        return f"Автор(id={self.id}, имя='{self.name}', год_рождения={self.birth_year})"

class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    year = Column(Integer)
    author_id = Column(Integer, ForeignKey("authors.id"))

    author = relationship("Author", back_populates="books")

    def __repr__(self):
        return f"Книга(id={self.id}, название='{self.title}', год={self.year})"

Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()

# Очищаем таблицу books от всех старых записей
session.query(Book).delete()
session.commit()

# Проверяем, есть ли авторы в базе
existing_authors = session.query(Author).all()

if not existing_authors:
    # Если авторов нет, создаем их
    author1 = Author(name="Лев Толстой", birth_year=1828)
    author2 = Author(name="Фёдор Достоевский", birth_year=1821)
    author3 = Author(name="Антон Павлович Чехов", birth_year=1860)
    session.add_all([author1, author2, author3])
    session.commit()
else:
    # Если авторы уже есть, получаем их из базы
    # Ищем по разным вариантам имени
    author1 = session.query(Author).filter(Author.name.in_(["Лев Толстой"])).first()
    author2 = session.query(Author).filter(Author.name.in_(["Фёдор Достоевский"])).first()
    author3 = session.query(Author).filter(Author.name.in_(["Антон Чехов", "Антон Павлович Чехов"])).first()
    
    # Если какой-то автор не найден, создаем его
    if not author1:
        author1 = Author(name="Лев Толстой", birth_year=1828)
        session.add(author1)
    if not author2:
        author2 = Author(name="Фёдор Достоевский", birth_year=1821)
        session.add(author2)
    if not author3:
        author3 = Author(name="Антон Павлович Чехов", birth_year=1860)
        session.add(author3)
    session.commit()

# Добавляем только книги с русскими названиями
russian_books = [
    Book(title="Война и мир", year=1869, author_id=author1.id),
    Book(title="Анна Каренина", year=1877, author_id=author1.id),
    Book(title="Преступление и наказание", year=1866, author_id=author2.id),
    Book(title="Идиот", year=1869, author_id=author2.id),
    Book(title="Вишнёвый сад", year=1904, author_id=author3.id),
]

session.add_all(russian_books)
session.commit()

print("\nВсе авторы:")
for author in session.query(Author).all():
    print(author.name)

author_to_update = session.query(Author).filter_by(name="Антон Чехов").first()
if author_to_update:
    author_to_update.name = "Антон Павлович Чехов"
    session.commit()

print("\nАвтор после изменения:")
print(author_to_update)

book_to_delete = session.query(Book).filter_by(title="Идиот").first()
if book_to_delete:
    session.delete(book_to_delete)
    session.commit()

print("\nВсе книги по убыванию года:")
for book in session.query(Book).order_by(Book.year.desc()).all():
    print(book)

print("\nКниги после 1950 года:")
books_after_1950 = session.query(Book).filter(Book.year > 1950).all()
if books_after_1950:
    for book in books_after_1950:
        print(book)
else:
    print("Нет книг, изданных после 1950 года")

print("\nПоиск автора:")
author = session.query(Author).filter_by(name="Лев Толстой").first()
print(author)

books_count = session.query(func.count(Book.id)).scalar()
print(f"\nКоличество книг: {books_count}")

print("\nПервые 3 книги по алфавиту:")
for book in session.query(Book).order_by(Book.title).limit(3).all():
    print(book)

session.close()