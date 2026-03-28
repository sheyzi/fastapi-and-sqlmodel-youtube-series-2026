from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession


class BaseRepository[T]:
    """
    A generic repository class that provides common database operations for a given SQLModel.

    This class can be extended by specific repositories for different models, allowing for code reuse and separation of concerns.
    """
    def __init__(self, model: type[T]):
        self.model = model


    async def get_by_id(self, db: AsyncSession, id: int) -> T | None:
        """
        Retrieve a single record by its ID.

        :param db: The database session to use for the query.
        :param id: The ID of the record to retrieve.
        :return: The record with the specified ID, or None if not found.
        """
        stmt = select(self.model).where(self.model.id == id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_all(self, db: AsyncSession, filters: dict[str, any] | None = None, limit: int | None = None, skip: int | None = None) -> list[T]:
        """
        Retrieve all records of the model.

        :param db: The database session to use for the query.
        :param filters: A dictionary of filters to apply to the query.
        :return: A list of all records of the model.
        """
        stmt = select(self.model)
        
        if filters:
            for field, value in filters.items():
                stmt = stmt.where(getattr(self.model, field) == value)
        
        if skip is not None:
            stmt = stmt.offset(skip)
        if limit is not None:
            stmt = stmt.limit(limit)


        result = await db.execute(stmt)
        return result.scalars().all()
    
    async def create(self, db: AsyncSession, obj: T) -> T:
        """
        Create a new record in the database.

        :param db: The database session to use for the operation.
        :param obj: The object to create, which should be an instance of the model.
        :return: The created record.
        """
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj
    
    async def delete(self, db: AsyncSession, id: int) -> None:
        """
        Delete a record by its ID.

        :param db: The database session to use for the operation.
        :param id: The ID of the record to delete.
        :return: None
        """
        obj = await self.get_by_id(db, id)

        if obj:
            await db.delete(obj)
            await db.commit()


    async def update(self, db: AsyncSession, id: int, obj: T) -> T | None:
        """
        Update a record by its ID.

        :param db: The database session to use for the operation.
        :param id: The ID of the record to update.
        :param obj: The object containing the updated data, which should be an instance of the model.
        :return: The updated record, or None if the record was not found.
        """
        existing_obj = await self.get_by_id(db, id)
        if not existing_obj:
            return None
        
        for key, value in obj.model_dump(exclude_unset=True).items():
            setattr(existing_obj, key, value)
        
        db.add(existing_obj)
        await db.commit()
        await db.refresh(existing_obj)
        return existing_obj
    


        
    