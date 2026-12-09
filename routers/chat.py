@router.post("/message", response_model=MessageResponse)
async def create_message(data: NewMessage, db: AsyncSession = Depends(get_session)):
    # проверка существования сессии
    session = await db.get(UserSession, data.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    # сохраняем сообщение пользователя
    message = UserMessage(session_id=data.session_id, role="user", message=data.message)
    db.add(message)
    await db.commit()
    await db.refresh(message)

    # получаем историю сообщений и ответов LLM этой сессии
    result = await db.execute(
        select(UserMessage)
        .where(UserMessage.session_id == data.session_id)
        .order_by(UserMessage.created_at)
    )
    history = [
        {"role": m.role, "content": m.message}
        for m in result.scalars()
    ]

    # отправляем историю в llm и получаем ответ
    answer = await llm(history)

    # сохраняем ответ LLM с ролью assistant в историю сообщений
    assistant_message = UserMessage(
        session_id=data.session_id,
        role="assistant",
        message=answer,
    )
    db.add(assistant_message)
    await db.commit()
    await db.refresh(assistant_message)

    return assistant_message
