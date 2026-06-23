"""
Media handlers for Serebro Telegram Bot
Handles photo and video uploads in FSM states
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, PhotoSize, Video, Document, InputMediaPhoto, InputMediaVideo, InputMediaDocument
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from datetime import datetime
import asyncio

from config.settings import settings, Messages
from utils.keyboards import Keyboards, CallbackData
from utils.states import UploadStates, StateData, StateTimeouts
from utils.logging_config import BotLoggers

# Initialize router and logger
router = Router()
logger = BotLoggers.get_handler_logger("media")

# Dictionary to track media group collections
media_group_buffers = {}


def build_upload_confirmation_text(name: str, salon: str, master_category: str, photo_count: int, video_count: int) -> str:
    """Build upload confirmation text shown before final submit"""
    return (
        f"📋 Подтверждение загрузки:\n\n"
        f"👤 Имя: {name}\n"
        f"📍 Салон: {salon}\n"
        f"🏷️ Категория: {master_category}\n"
        f"📸 Фото: {photo_count}\n"
        f"🎥 Видео: {video_count}\n\n"
        f"Все данные верны?"
    )

@router.message(StateFilter(UploadStates.waiting_for_media), F.photo)
async def handle_photo_upload(message: Message, state: FSMContext):
    """Handle photo uploads in waiting_for_media state"""
    try:
        user_id = message.from_user.id
        logger.info(f"User {user_id} uploaded a photo")
        
        # Get current state data
        data = await state.get_data()
        photos = data.get(StateData.PHOTOS, [])
        photo_count = data.get(StateData.PHOTO_COUNT, 0)
        
        # Get the highest resolution photo
        photo = message.photo[-1]  # Last photo is highest resolution
        
        # Handle media group collection if part of album
        if message.media_group_id:
            await handle_media_group_item(message, state, "photo", photo.file_id)
            return
        
        # Add photo to collection
        photos.append({
            'file_id': photo.file_id,
            'file_unique_id': photo.file_unique_id,
            'width': photo.width,
            'height': photo.height,
            'file_size': photo.file_size,
            'timestamp': datetime.now().isoformat()
        })
        
        photo_count += 1
        
        # Update state data
        await state.update_data({
            StateData.PHOTOS: photos,
            StateData.PHOTO_COUNT: photo_count
        })
        
        # Send confirmation message - only for the first file to show continue button
        data = await state.get_data()
        total_uploaded = data.get(StateData.PHOTO_COUNT, 0) + data.get(StateData.VIDEO_COUNT, 0)
        
        if total_uploaded == 1:
            # Show continue button only for the first file
            await message.answer(
                f"✅ Файл загружен! Продолжайте загружать или нажмите 'Продолжить'",
                reply_markup=Keyboards.media_upload_progress()
            )
        # No confirmation message for subsequent files to avoid spam
        
        logger.info(f"User {user_id} now has {photo_count} photos uploaded")
        
    except Exception as e:
        logger.error(f"Error handling photo upload: {e}")
        await message.answer(
            "❌ Произошла ошибка при загрузке фото. Попробуйте еще раз.",
            reply_markup=Keyboards.upload_actions()
        )

@router.message(StateFilter(UploadStates.waiting_for_media), F.video)
async def handle_video_upload(message: Message, state: FSMContext):
    """Handle video uploads in waiting_for_media state"""
    try:
        user_id = message.from_user.id
        logger.info(f"User {user_id} uploaded a video")
        
        # Get current state data
        data = await state.get_data()
        videos = data.get(StateData.VIDEOS, [])
        video_count = data.get(StateData.VIDEO_COUNT, 0)
        
        video = message.video
        
        # Handle media group collection if part of album
        if message.media_group_id:
            await handle_media_group_item(message, state, "video", video.file_id)
            return
        
        # Add video to collection
        videos.append({
            'file_id': video.file_id,
            'file_unique_id': video.file_unique_id,
            'width': video.width,
            'height': video.height,
            'duration': video.duration,
            'file_size': video.file_size,
            'mime_type': video.mime_type,
            'thumbnail': video.thumbnail.file_id if video.thumbnail else None,
            'timestamp': datetime.now().isoformat()
        })
        
        video_count += 1
        
        # Update state data
        await state.update_data({
            StateData.VIDEOS: videos,
            StateData.VIDEO_COUNT: video_count
        })
        
        # Send confirmation message - only for the first file to show continue button
        data = await state.get_data()
        total_uploaded = data.get(StateData.PHOTO_COUNT, 0) + data.get(StateData.VIDEO_COUNT, 0)
        
        if total_uploaded == 1:
            # Show continue button only for the first file
            await message.answer(
                f"✅ Файл загружен! Продолжайте загружать или нажмите 'Продолжить'",
                reply_markup=Keyboards.media_upload_progress()
            )
        # No confirmation message for subsequent files to avoid spam
        
        logger.info(f"User {user_id} now has {video_count} videos uploaded")
        
    except Exception as e:
        logger.error(f"Error handling video upload: {e}")
        await message.answer(
            "❌ Произошла ошибка при загрузке видео. Попробуйте еще раз.",
            reply_markup=Keyboards.upload_actions()
        )

@router.message(StateFilter(UploadStates.waiting_for_media), F.document)
async def handle_document_upload(message: Message, state: FSMContext):
    """Handle document uploads (might be videos sent as files)"""
    try:
        user_id = message.from_user.id
        document = message.document
        
        logger.info(f"User {user_id} uploaded a document: {document.mime_type}")
        
        # Check if document is a video/image file
        if document.mime_type and document.mime_type.startswith(('video/', 'image/')):
            # Get current state data
            data = await state.get_data()
            
            if document.mime_type.startswith('video/'):
                videos = data.get(StateData.VIDEOS, [])
                video_count = data.get(StateData.VIDEO_COUNT, 0)
                
                # Add document video to collection
                videos.append({
                    'file_id': document.file_id,
                    'file_unique_id': document.file_unique_id,
                    'file_name': document.file_name,
                    'mime_type': document.mime_type,
                    'file_size': document.file_size,
                    'thumbnail': document.thumbnail.file_id if document.thumbnail else None,
                    'timestamp': datetime.now().isoformat(),
                    'is_document': True
                })
                
                video_count += 1
                await state.update_data({
                    StateData.VIDEOS: videos,
                    StateData.VIDEO_COUNT: video_count
                })
                
                # Check if this is the first uploaded file to show continue button
                total_uploaded = data.get(StateData.PHOTO_COUNT, 0) + video_count
                
                if total_uploaded == 1:
                    # Show continue button only for the first file
                    await message.answer(
                        f"✅ Файл загружен! Продолжайте загружать или нажмите 'Продолжить'",
                        reply_markup=Keyboards.media_upload_progress()
                    )
                # No confirmation message for subsequent files to avoid spam
                
            elif document.mime_type.startswith('image/'):
                photos = data.get(StateData.PHOTOS, [])
                photo_count = data.get(StateData.PHOTO_COUNT, 0)
                
                # Add document image to collection
                photos.append({
                    'file_id': document.file_id,
                    'file_unique_id': document.file_unique_id,
                    'file_name': document.file_name,
                    'mime_type': document.mime_type,
                    'file_size': document.file_size,
                    'timestamp': datetime.now().isoformat(),
                    'is_document': True
                })
                
                photo_count += 1
                await state.update_data({
                    StateData.PHOTOS: photos,
                    StateData.PHOTO_COUNT: photo_count
                })
                
                # Check if this is the first uploaded file to show continue button
                total_uploaded = data.get(StateData.VIDEO_COUNT, 0) + photo_count
                
                if total_uploaded == 1:
                    # Show continue button only for the first file
                    await message.answer(
                        f"✅ Файл загружен! Продолжайте загружать или нажмите 'Продолжить'",
                        reply_markup=Keyboards.media_upload_progress()
                    )
                # No confirmation message for subsequent files to avoid spam
        else:
            # Not a media file
            await message.answer(
                "⚠️ Пожалуйста, загружайте только фото и видео файлы.",
                reply_markup=Keyboards.upload_actions()
            )
            
    except Exception as e:
        logger.error(f"Error handling document upload: {e}")
        await message.answer(
            "❌ Произошла ошибка при обработке файла.",
            reply_markup=Keyboards.upload_actions()
        )

async def handle_media_group_item(message: Message, state: FSMContext, media_type: str, file_id: str):
    """Handle individual items in a media group (album)"""
    try:
        user_id = message.from_user.id
        media_group_id = message.media_group_id
        
        # Initialize media group buffer for this group
        if media_group_id not in media_group_buffers:
            media_group_buffers[media_group_id] = {
                'user_id': user_id,
                'items': [],
                'task': None,
                'message': message
            }
        
        # Add item to buffer
        item_data = {
            'type': media_type,
            'file_id': file_id,
            'timestamp': datetime.now().isoformat()
        }
        
        if media_type == "photo" and message.photo:
            photo = message.photo[-1]
            item_data.update({
                'file_unique_id': photo.file_unique_id,
                'width': photo.width,
                'height': photo.height,
                'file_size': photo.file_size
            })
        elif media_type == "video" and message.video:
            video = message.video
            item_data.update({
                'file_unique_id': video.file_unique_id,
                'width': video.width,
                'height': video.height,
                'duration': video.duration,
                'file_size': video.file_size,
                'mime_type': video.mime_type,
                'thumbnail': video.thumbnail.file_id if video.thumbnail else None
            })
        
        media_group_buffers[media_group_id]['items'].append(item_data)
        
        # Cancel previous task if exists
        if media_group_buffers[media_group_id]['task']:
            media_group_buffers[media_group_id]['task'].cancel()
        
        # Store message reference for bot access
        media_group_buffers[media_group_id]['message'] = message
        
        # Schedule processing after delay
        media_group_buffers[media_group_id]['task'] = asyncio.create_task(
            process_media_group_after_delay(media_group_id, state)
        )
        
        logger.info(f"Added {media_type} to media group {media_group_id}, "
                   f"total items: {len(media_group_buffers[media_group_id]['items'])}")
        
    except Exception as e:
        logger.error(f"Error handling media group item: {e}")

async def process_media_group_after_delay(media_group_id: str, state: FSMContext):
    """Process collected media group after delay"""
    try:
        # Wait for all items to arrive
        await asyncio.sleep(StateTimeouts.MEDIA_GROUP_COLLECTION)
        
        if media_group_id not in media_group_buffers:
            return
        
        buffer = media_group_buffers[media_group_id]
        items = buffer['items']
        user_id = buffer['user_id']
        message = buffer['message']
        
        # Get current state data
        data = await state.get_data()
        photos = data.get(StateData.PHOTOS, [])
        videos = data.get(StateData.VIDEOS, [])
        photo_count = data.get(StateData.PHOTO_COUNT, 0)
        video_count = data.get(StateData.VIDEO_COUNT, 0)
        
        # Process items
        photos_added = 0
        videos_added = 0
        
        for item in items:
            if item['type'] == 'photo':
                photos.append(item)
                photos_added += 1
            elif item['type'] == 'video':
                videos.append(item)
                videos_added += 1
        
        photo_count += photos_added
        video_count += videos_added
        
        # Update state data
        await state.update_data({
            StateData.PHOTOS: photos,
            StateData.VIDEOS: videos,
            StateData.PHOTO_COUNT: photo_count,
            StateData.VIDEO_COUNT: video_count
        })
        
        # Send confirmation to user
        total_added = photos_added + videos_added
        message_text = f"✅ Альбом добавлен! ({total_added} файлов)\n"
        if photos_added > 0:
            message_text += f"📸 Фото: {photos_added}\n"
        if videos_added > 0:
            message_text += f"🎥 Видео: {videos_added}\n"
        message_text += "\nПродолжайте загружать медиафайлы или нажмите кнопку для продолжения."
        
        # Send confirmation message using the stored message reference
        await message.answer(
            message_text,
            reply_markup=Keyboards.media_upload_progress()
        )
        
        logger.info(f"Processed media group for user {user_id}: "
                   f"{photos_added} photos, {videos_added} videos")
        
        # Clean up buffer
        del media_group_buffers[media_group_id]
        
    except Exception as e:
        logger.error(f"Error processing media group {media_group_id}: {e}")
        # Clean up buffer on error
        if media_group_id in media_group_buffers:
            del media_group_buffers[media_group_id]

async def forward_media_to_admin(
    bot,
    photos: list,
    videos: list,
    name: str,
    salon: str,
    master_category: str,
    user_id: int
):
    """Forward uploaded media files to admin chat"""
    try:
        # Use MEDIA_CHAT_ID for media files, ADMIN_CHAT_ID for notifications
        media_chat_id = settings.MEDIA_CHAT_ID
        
        # Create description message
        description = (
            f"📸 Медиафайлы от: {name}\n"
            f"📍 Салон: {salon}\n"
            f"🏷️ Категория: {master_category}\n"
            f"🆔 User ID: {user_id}"
        )
        
        # Send description first
        await bot.send_message(
            chat_id=media_chat_id,
            text=description
        )
        
        # Then send media files without captions to avoid duplication
        
        # Forward photos
        if photos:
            if len(photos) == 1:
                # Single photo
                photo = photos[0]
                if photo.get('is_document', False):
                    # Send as document to preserve quality
                    await bot.send_document(
                        chat_id=media_chat_id,
                        document=photo['file_id']
                    )
                    logger.info(f"Forwarded single photo document to media chat from user {user_id}")
                else:
                    # Send as regular photo
                    await bot.send_photo(
                        chat_id=media_chat_id,
                        photo=photo['file_id']
                    )
                    logger.info(f"Forwarded single photo to media chat from user {user_id}")
            else:
                # Multiple photos as media group
                media_group = []
                for i, photo in enumerate(photos):
                    # No captions since description was sent separately
                    if photo.get('is_document', False):
                        # Add as document to preserve quality
                        media_group.append(
                            InputMediaDocument(
                                media=photo['file_id']
                            )
                        )
                    else:
                        # Add as regular photo
                        media_group.append(
                            InputMediaPhoto(
                                media=photo['file_id']
                            )
                        )
                
                await bot.send_media_group(
                    chat_id=media_chat_id,
                    media=media_group
                )
                logger.info(f"Forwarded {len(photos)} photos as media group to media chat from user {user_id}")
        
        # Forward videos
        if videos:
            if len(videos) == 1:
                # Single video
                video = videos[0]
                
                if video.get('is_document', False):
                    # Send as document to preserve quality
                    await bot.send_document(
                        chat_id=media_chat_id,
                        document=video['file_id']
                    )
                    logger.info(f"Forwarded single video document to media chat from user {user_id}")
                else:
                    # Send as regular video
                    await bot.send_video(
                        chat_id=media_chat_id,
                        video=video['file_id']
                    )
                    logger.info(f"Forwarded single video to media chat from user {user_id}")
            else:
                # Multiple videos as media group
                media_group = []
                for i, video in enumerate(videos):
                    # No captions since description was sent separately
                    if video.get('is_document', False):
                        # Add as document to preserve quality
                        media_group.append(
                            InputMediaDocument(
                                media=video['file_id']
                            )
                        )
                    else:
                        # Add as regular video
                        media_group.append(
                            InputMediaVideo(
                                media=video['file_id']
                            )
                        )
                
                await bot.send_media_group(
                    chat_id=media_chat_id,
                    media=media_group
                )
                logger.info(f"Forwarded {len(videos)} videos as media group to media chat from user {user_id}")
                
    except Exception as e:
        logger.error(f"Failed to forward media files to admin: {e}")
        raise

@router.callback_query(F.data == CallbackData.CONTINUE_UPLOAD, StateFilter(UploadStates.waiting_for_media))
async def callback_continue_upload(callback: CallbackQuery, state: FSMContext):
    """Handle continue upload button - move to salon selection"""
    try:
        user_id = callback.from_user.id
        
        # Get current uploaded media count
        data = await state.get_data()
        photo_count = data.get(StateData.PHOTO_COUNT, 0)
        video_count = data.get(StateData.VIDEO_COUNT, 0)
        total_media = photo_count + video_count
        
        if total_media == 0:
            await callback.answer("⚠️ Сначала загрузите хотя бы одно фото или видео!", show_alert=True)
            return
        
        logger.info(f"User {user_id} continuing upload with {total_media} media files")
        
        # Move to salon selection state
        await state.set_state(UploadStates.waiting_for_salon)
        
        # Format proper Russian plurals for files count
        def get_file_word(count):
            if count % 10 == 1 and count % 100 != 11:
                return "файл"
            elif count % 10 in [2, 3, 4] and count % 100 not in [12, 13, 14]:
                return "файла"
            else:
                return "файлов"
        
        def get_photo_word(count):
            if count % 10 == 1 and count % 100 != 11:
                return "фото"
            else:
                return "фото"
        
        def get_video_word(count):
            if count % 10 == 1 and count % 100 != 11:
                return "видео"
            else:
                return "видео"
        
        await callback.message.edit_text(
            f"📸 Загружено {total_media} {get_file_word(total_media)}\n"
            f"🔹 Фото: {photo_count} {get_photo_word(photo_count)}\n"
            f"🔹 Видео: {video_count} {get_video_word(video_count)}\n\n"
            "🏢 Теперь выберите салон:",
            reply_markup=Keyboards.salon_selection()
        )
        
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Error in continue upload callback: {e}")
        await callback.answer("Произошла ошибка", show_alert=True)

@router.callback_query(F.data == CallbackData.SHOW_UPLOADED, StateFilter(UploadStates.waiting_for_media))
async def callback_show_uploaded(callback: CallbackQuery, state: FSMContext):
    """Show summary of uploaded media"""
    try:
        user_id = callback.from_user.id
        
        # Get current uploaded media
        data = await state.get_data()
        photos = data.get(StateData.PHOTOS, [])
        videos = data.get(StateData.VIDEOS, [])
        
        # Create short summary for callback alert (under 200 chars)
        total_photos = len(photos)
        total_videos = len(videos)
        
        if total_photos > 0 or total_videos > 0:
            summary_text = f"📊 Загружено: {total_photos} фото, {total_videos} видео. Продолжайте загрузку или нажмите 'Продолжить'."
        else:
            summary_text = "📊 Пока ничего не загружено. Выберите медиафайлы для загрузки."
        
        await callback.answer(summary_text, show_alert=True)
        
    except Exception as e:
        logger.error(f"Error showing uploaded media: {e}")
        await callback.answer("Произошла ошибка", show_alert=True)

@router.callback_query(lambda c: CallbackData.is_salon_callback(c.data), StateFilter(UploadStates.waiting_for_salon))
async def callback_salon_selection(callback: CallbackQuery, state: FSMContext):
    """Handle salon selection callbacks"""
    try:
        user_id = callback.from_user.id
        
        # Parse salon index from callback data
        salon_index = CallbackData.parse_salon_callback(callback.data)
        
        # Validate salon index
        if salon_index < 0 or salon_index >= len(settings.SALONS):
            await callback.answer("❌ Неверный выбор салона", show_alert=True)
            return
        
        selected_salon = settings.SALONS[salon_index]
        logger.info(f"User {user_id} selected salon: {selected_salon}")
        
        # Save selected salon to state data and require category selection
        await state.update_data({
            StateData.SALON: selected_salon,
            StateData.MASTER_CATEGORY: None
        })
        
        # Move to master category selection state
        await state.set_state(UploadStates.waiting_for_master_category)
        
        # Send category selection prompt
        await callback.message.edit_text(
            f"📍 Выбранный салон: {selected_salon}\n\n"
            f"{Messages.CHOOSE_MASTER_CATEGORY}",
            reply_markup=Keyboards.master_category_selection()
        )
        
        await callback.answer()
        
    except ValueError as e:
        logger.error(f"Error parsing salon callback data: {e}")
        await callback.answer("❌ Ошибка выбора салона", show_alert=True)
    except Exception as e:
        logger.error(f"Error in salon selection callback: {e}")
        await callback.answer("❌ Произошла ошибка", show_alert=True)

@router.callback_query(lambda c: CallbackData.is_master_category_callback(c.data), StateFilter(UploadStates.waiting_for_master_category))
async def callback_master_category_selection(callback: CallbackQuery, state: FSMContext):
    """Handle master category selection callbacks"""
    try:
        user_id = callback.from_user.id

        category_index = CallbackData.parse_master_category_callback(callback.data)

        if category_index < 0 or category_index >= len(settings.MASTER_CATEGORIES):
            await callback.answer("❌ Неверный выбор категории", show_alert=True)
            return

        selected_category = settings.MASTER_CATEGORIES[category_index]
        logger.info(f"User {user_id} selected master category: {selected_category}")

        await state.update_data({StateData.MASTER_CATEGORY: selected_category})

        data = await state.get_data()
        salon = data.get(StateData.SALON, "Не выбран")
        existing_name = data.get(StateData.USER_NAME)

        if existing_name:
            photo_count = data.get(StateData.PHOTO_COUNT, 0)
            video_count = data.get(StateData.VIDEO_COUNT, 0)

            await state.set_state(UploadStates.confirming_upload)
            await callback.message.edit_text(
                build_upload_confirmation_text(
                    existing_name,
                    salon,
                    selected_category,
                    photo_count,
                    video_count
                ),
                reply_markup=Keyboards.upload_confirmation(
                    salon,
                    existing_name,
                    photo_count,
                    video_count,
                    selected_category
                )
            )
        else:
            await state.set_state(UploadStates.waiting_for_name)
            await callback.message.edit_text(
                f"📍 Выбранный салон: {salon}\n"
                f"🏷️ Категория: {selected_category}\n\n"
                f"👤 Теперь введите ваше имя и фамилию\n"
                f"(точно как в программе yclients):",
                reply_markup=Keyboards.back_to_main()
            )

        await callback.answer()

    except ValueError as e:
        logger.error(f"Error parsing master category callback data: {e}")
        await callback.answer("❌ Ошибка выбора категории", show_alert=True)
    except Exception as e:
        logger.error(f"Error in master category selection callback: {e}")
        await callback.answer("❌ Произошла ошибка", show_alert=True)

@router.callback_query(F.data == CallbackData.BACK_TO_SALON, StateFilter(UploadStates.waiting_for_master_category))
async def callback_back_to_salon(callback: CallbackQuery, state: FSMContext):
    """Handle back to salon selection button from master category selection"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} going back to salon selection from category selection")

        await state.set_state(UploadStates.waiting_for_salon)

        await callback.message.edit_text(
            "🏢 Выберите салон:",
            reply_markup=Keyboards.salon_selection()
        )

        await callback.answer()

    except Exception as e:
        logger.error(f"Error in back to salon callback: {e}")
        await callback.answer("❌ Произошла ошибка", show_alert=True)

@router.callback_query(F.data == CallbackData.BACK_TO_UPLOAD, StateFilter(UploadStates.waiting_for_salon))
async def callback_back_to_upload(callback: CallbackQuery, state: FSMContext):
    """Handle back to upload button from salon selection"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} going back to media upload from salon selection")
        
        # Get current media count
        data = await state.get_data()
        photo_count = data.get(StateData.PHOTO_COUNT, 0)
        video_count = data.get(StateData.VIDEO_COUNT, 0)
        total_media = photo_count + video_count
        
        # Move back to media upload state
        await state.set_state(UploadStates.waiting_for_media)
        
        # Update message
        await callback.message.edit_text(
            f"📸 Загружено медиафайлов: {total_media}\n"
            f"🔹 Фото: {photo_count}\n"
            f"🔹 Видео: {video_count}\n\n"
            f"Продолжайте загружать медиафайлы или нажмите 'Продолжить'.",
            reply_markup=Keyboards.media_upload_progress()
        )
        
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Error in back to upload callback: {e}")
        await callback.answer("❌ Произошла ошибка", show_alert=True)

# Handle name input in waiting_for_name state
@router.message(StateFilter(UploadStates.waiting_for_name), F.text)
async def handle_name_input(message: Message, state: FSMContext):
    """Handle name input from user"""
    try:
        user_id = message.from_user.id
        name = message.text.strip()
        
        logger.info(f"User {user_id} entered name: {name}")
        
        # Validate name input
        if len(name) < 2:
            await message.answer(
                "❌ Имя слишком короткое. Введите имя и фамилию (минимум 2 символа):",
                reply_markup=Keyboards.back_to_main()
            )
            return
        
        if len(name) > 100:
            await message.answer(
                "❌ Имя слишком длинное. Введите более короткое имя:",
                reply_markup=Keyboards.back_to_main()
            )
            return
        
        # Save name to state data
        await state.update_data({StateData.USER_NAME: name})
        
        # Get all data for confirmation
        data = await state.get_data()
        salon = data.get(StateData.SALON, "Не выбран")
        master_category = data.get(StateData.MASTER_CATEGORY, "Не выбрана")
        photo_count = data.get(StateData.PHOTO_COUNT, 0)
        video_count = data.get(StateData.VIDEO_COUNT, 0)
        
        # Move to confirmation state
        await state.set_state(UploadStates.confirming_upload)
        logger.info(f"User {user_id} moved to confirming_upload state")
        
        confirmation_text = build_upload_confirmation_text(
            name,
            salon,
            master_category,
            photo_count,
            video_count
        )
        
        keyboard = Keyboards.upload_confirmation(
            salon,
            name,
            photo_count,
            video_count,
            master_category
        )
        logger.info(f"User {user_id} sent confirmation keyboard with {len(keyboard.inline_keyboard)} buttons")
        
        await message.answer(
            confirmation_text,
            reply_markup=keyboard
        )
        
    except Exception as e:
        logger.error(f"Error handling name input: {e}")
        await message.answer(
            "❌ Произошла ошибка при обработке имени. Попробуйте еще раз:",
            reply_markup=Keyboards.back_to_main()
        )

# Handle text messages in media upload state
@router.message(StateFilter(UploadStates.waiting_for_media), F.text)
async def handle_text_in_media_state(message: Message, state: FSMContext):
    """Handle text messages when waiting for media"""
    try:
        user_id = message.from_user.id
        text = message.text.lower()
        
        logger.info(f"User {user_id} sent text in media state: {text}")
        
        if text in ['отмена', 'cancel', 'стоп', 'stop']:
            # User wants to cancel
            await state.clear()
            await message.answer(
                "❌ Загрузка отменена. Вы вернулись в главное меню.",
                reply_markup=Keyboards.main_menu()
            )
            return
        
        # Remind user to upload media
        await message.answer(
            "📤 Пожалуйста, загрузите фото или видео, или используйте кнопки для навигации.",
            reply_markup=Keyboards.upload_actions()
        )
        
    except Exception as e:
        logger.error(f"Error handling text in media state: {e}")
        await message.answer(Messages.ERROR_MESSAGE)

# Handle any other content types in media upload state
@router.message(StateFilter(UploadStates.waiting_for_media))
async def handle_unsupported_media(message: Message, state: FSMContext):
    """Handle unsupported content types in media upload state"""
    try:
        user_id = message.from_user.id
        content_type = message.content_type
        
        logger.info(f"User {user_id} sent unsupported content type: {content_type}")
        
        await message.answer(
            f"⚠️ Тип контента '{content_type}' не поддерживается.\n"
            "Пожалуйста, загружайте только фото и видео.",
            reply_markup=Keyboards.upload_actions()
        )
        
    except Exception as e:
        logger.error(f"Error handling unsupported media: {e}")
        await message.answer(Messages.ERROR_MESSAGE)

@router.callback_query(F.data == CallbackData.CONFIRM_UPLOAD, StateFilter(UploadStates.confirming_upload))
async def callback_confirm_upload(callback: CallbackQuery, state: FSMContext):
    """Handle upload confirmation - send data to Google Sheets and notify admin"""
    try:
        user_id = callback.from_user.id
        
        logger.info(f"CONFIRM_UPLOAD callback received from user {user_id}")
        
        # Get all data from FSM state
        data = await state.get_data()
        name = data.get(StateData.USER_NAME, "Не указано")
        salon = data.get(StateData.SALON, "Не выбран")
        master_category = data.get(StateData.MASTER_CATEGORY, "Не выбрана")
        photo_count = data.get(StateData.PHOTO_COUNT, 0)
        video_count = data.get(StateData.VIDEO_COUNT, 0)
        photos = data.get(StateData.PHOTOS, [])
        videos = data.get(StateData.VIDEOS, [])
        
        logger.info(
            f"User {user_id} confirming upload: {name} from {salon}, "
            f"category={master_category}, {photo_count} photos, {video_count} videos"
        )
        
        # Import Google Sheets service and Bot from the handler context
        from services.google_sheets import GoogleSheetsService
        
        # Initialize Google Sheets service
        sheets_service = GoogleSheetsService()
        
        # Add record to Google Sheets
        sheets_result = await sheets_service.add_upload_record(
            name=name,
            salon=salon,
            master_category=master_category,
            photo_count=photo_count,
            video_count=video_count,
            telegram_id=user_id
        )
        
        # Always send notification to admin chat (even if Google Sheets fails)
        try:
            notification_text = (
                f"📸 Новая загрузка материалов\n\n"
                f"👤 Имя: {name}\n"
                f"📍 Салон: {salon}\n"
                f"🏷️ Категория: {master_category}\n"
                f"📸 Фото: {photo_count}\n"
                f"🎥 Видео: {video_count}\n"
                f"🆔 Telegram ID: {user_id}\n"
                f"📅 Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            )
            
            # Add Google Sheets status to notification
            if sheets_result['success']:
                notification_text += "✅ Данные сохранены в Google Sheets"
            else:
                notification_text += f"❌ Ошибка Google Sheets: {sheets_result.get('error', 'Unknown error')}"
            
            # Get bot instance from callback to send notification
            await callback.bot.send_message(
                chat_id=settings.ADMIN_CHAT_ID,
                text=notification_text
            )
            
            logger.info(f"Notification sent to admin chat {settings.ADMIN_CHAT_ID}")
            
        except Exception as e:
            logger.error(f"Failed to send notification to admin chat: {e}")
            # Continue execution even if notification fails
        
        # Forward media files to media chat
        try:
            logger.info(f"Attempting to forward {len(photos)} photos and {len(videos)} videos to MEDIA_CHAT_ID: {settings.MEDIA_CHAT_ID}")
            await forward_media_to_admin(callback.bot, photos, videos, name, salon, master_category, user_id)
            logger.info(f"Media files successfully forwarded to media chat for user {user_id}")
        except Exception as media_error:
            logger.error(f"Failed to forward media files to media chat: {media_error}")
            # Try to notify admin about the error
            try:
                await callback.bot.send_message(
                    chat_id=settings.ADMIN_CHAT_ID,
                    text=f"⚠️ Ошибка пересылки медиафайлов:\n{str(media_error)}\n\nПроверьте права бота в медиа-чате."
                )
            except:
                pass
            # Continue execution - this is not critical
        
        # Clear FSM state
        await state.clear()
        
        # Send message to user based on Google Sheets result
        if sheets_result['success']:
            logger.info(f"Successfully added record to Google Sheets for user {user_id}")
            
            success_text = (
                f"✅ Загрузка успешно завершена!\n\n"
                f"📊 Ваши данные:\n"
                f"👤 Имя: {name}\n"
                f"📍 Салон: {salon}\n"
                f"🏷️ Категория: {master_category}\n"
                f"📸 Фото: {photo_count}\n"
                f"🎥 Видео: {video_count}\n\n"
                f"Материалы отправлены на обработку. Спасибо!"
            )
            
            await callback.message.edit_text(
                success_text,
                reply_markup=Keyboards.main_menu()
            )
            
            await callback.answer("✅ Загрузка завершена!")
            
        else:
            logger.error(f"Failed to save record to Google Sheets for user {user_id}: {sheets_result.get('error')}")
            
            # Send partial success message - materials received but not saved to sheets
            warning_text = (
                f"⚠️ Загрузка частично завершена\n\n"
                f"📊 Ваши данные:\n"
                f"👤 Имя: {name}\n"
                f"📍 Салон: {salon}\n"
                f"🏷️ Категория: {master_category}\n"
                f"📸 Фото: {photo_count}\n"
                f"🎥 Видео: {video_count}\n\n"
                f"Материалы получены, но возникла проблема с сохранением в базу данных.\n"
                f"Администрация уведомлена о загрузке."
            )
            
            await callback.message.edit_text(
                warning_text,
                reply_markup=Keyboards.main_menu()
            )
            
            await callback.answer("⚠️ Материалы получены, но есть проблемы с сохранением", show_alert=True)
            
    except Exception as e:
        logger.error(f"Error in confirm upload callback: {e}")
        await callback.answer("❌ Произошла ошибка при подтверждении загрузки", show_alert=True)

@router.callback_query(F.data == CallbackData.EDIT_NAME, StateFilter(UploadStates.confirming_upload))
async def callback_edit_name(callback: CallbackQuery, state: FSMContext):
    """Handle edit name button - go back to name input"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} editing name from confirmation")
        
        # Move back to name input state
        await state.set_state(UploadStates.waiting_for_name)
        
        # Get current data
        data = await state.get_data()
        salon = data.get(StateData.SALON, "Не выбран")
        master_category = data.get(StateData.MASTER_CATEGORY, "Не выбрана")
        
        await callback.message.edit_text(
            f"📍 Выбранный салон: {salon}\n"
            f"🏷️ Категория: {master_category}\n\n"
            f"👤 Введите ваше имя и фамилию\n"
            f"(точно как в программе yclients):",
            reply_markup=Keyboards.back_to_main()
        )
        
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Error in edit name callback: {e}")
        await callback.answer("❌ Произошла ошибка", show_alert=True)

@router.callback_query(F.data == CallbackData.EDIT_MASTER_CATEGORY, StateFilter(UploadStates.confirming_upload))
async def callback_edit_master_category(callback: CallbackQuery, state: FSMContext):
    """Handle edit master category button - go back to category selection"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} editing master category from confirmation")

        await state.set_state(UploadStates.waiting_for_master_category)

        data = await state.get_data()
        salon = data.get(StateData.SALON, "Не выбран")

        await callback.message.edit_text(
            f"📍 Выбранный салон: {salon}\n\n"
            f"{Messages.CHOOSE_MASTER_CATEGORY}",
            reply_markup=Keyboards.master_category_selection()
        )

        await callback.answer()

    except Exception as e:
        logger.error(f"Error in edit master category callback: {e}")
        await callback.answer("❌ Произошла ошибка", show_alert=True)

@router.callback_query(F.data == CallbackData.EDIT_SALON, StateFilter(UploadStates.confirming_upload))
async def callback_edit_salon(callback: CallbackQuery, state: FSMContext):
    """Handle edit salon button - go back to salon selection"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} editing salon from confirmation")
        
        # Move back to salon selection state
        await state.set_state(UploadStates.waiting_for_salon)
        await state.update_data({StateData.MASTER_CATEGORY: None})
        
        # Get current media count
        data = await state.get_data()
        photo_count = data.get(StateData.PHOTO_COUNT, 0)
        video_count = data.get(StateData.VIDEO_COUNT, 0)
        total_media = photo_count + video_count
        
        # Format proper Russian plurals for files count
        def get_file_word(count):
            if count % 10 == 1 and count % 100 != 11:
                return "файл"
            elif count % 10 in [2, 3, 4] and count % 100 not in [12, 13, 14]:
                return "файла"
            else:
                return "файлов"
        
        await callback.message.edit_text(
            f"📸 Загружено {total_media} {get_file_word(total_media)}\n"
            f"🔹 Фото: {photo_count}\n"
            f"🔹 Видео: {video_count}\n\n"
            "🏢 Выберите салон:",
            reply_markup=Keyboards.salon_selection()
        )
        
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Error in edit salon callback: {e}")
        await callback.answer("❌ Произошла ошибка", show_alert=True)

@router.callback_query(F.data == CallbackData.CANCEL_UPLOAD, StateFilter(UploadStates.confirming_upload))
async def callback_cancel_upload_from_confirmation(callback: CallbackQuery, state: FSMContext):
    """Handle cancel upload from confirmation"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} cancelling upload from confirmation")
        
        # Clear FSM state
        await state.clear()
        
        await callback.message.edit_text(
            "❌ Загрузка отменена. Все данные удалены.\n\n"
            "Вы можете начать новую загрузку в любое время.",
            reply_markup=Keyboards.main_menu()
        )
        
        await callback.answer("Загрузка отменена")
        
    except Exception as e:
        logger.error(f"Error in cancel upload callback: {e}")
        await callback.answer("❌ Произошла ошибка", show_alert=True)

# Add debug handler for ALL callback queries in confirming_upload state (catch-all)
@router.callback_query(StateFilter(UploadStates.confirming_upload))
async def debug_confirming_callbacks(callback: CallbackQuery, state: FSMContext):
    """Debug handler to catch ALL unhandled callbacks in confirming_upload state"""
    user_id = callback.from_user.id
    logger.warning(f"UNHANDLED CALLBACK: User {user_id} sent callback '{callback.data}' in confirming_upload state")
    
    # Answer callback to prevent timeout
    await callback.answer("⚠️ Неизвестная команда", show_alert=True)

# Export router
__all__ = ["router"]
