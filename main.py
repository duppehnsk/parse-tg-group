import asyncio
import random
from telethon import TelegramClient
from telethon.tl.functions.contacts import SearchRequest
from telethon.tl.functions.channels import GetFullChannelRequest
from telethon.tl.functions.messages import SendMessageRequest
from telethon.errors import ChatWriteForbiddenError, PeerIdInvalidError
from telethon.tl.functions.channels import JoinChannelRequest

# Замените ниже ваши данные
api_id = 'API_ID'
api_hash = 'API-HASH'
phone = 'PHONE_FOR_AUTH'
ran_interval_min = 2
ran_interval_max = 15

client = TelegramClient('session_name', api_id, api_hash)

def read_lines_from_file(filename):
    """Чтение строк из файла в список."""
    with open(filename, 'r', encoding='utf-8') as file:
        return [line.strip() for line in file]

async def main():
    #await client.start(phone=phone)
    
    # Чтение ключевых слов и типов чатов
    keywords = read_lines_from_file('keywords.txt')  
    chat_types = read_lines_from_file('chat_types.txt')  

    # Открываем файл для записи
    with open('channels_output.txt', 'w', encoding='utf-8') as file:
        for keyword in keywords:
            for chat_type in chat_types:
                search_query = f"{keyword} {chat_type}"
                print(f"Поиск: {search_query}")
                
                result = await client(SearchRequest(search_query, limit=10))
                for chat in result.chats:
                    if hasattr(chat, 'megagroup') or hasattr(chat, 'broadcast'):
                        try:
                            full_channel = await client(GetFullChannelRequest(chat))
                            #participants_count = full_channel.full_chat.participants_count тут типо скок рыл в канале
                            
                            # Проверяем, есть ли у чата username
                            if chat.username:
                                link = f"https://t.me/{chat.username}"
                            else:
                                link = "Нет ссылки"
                            
                            # Проверяем возможность отправки сообщения
                            can_send_message = False
                            try:
                                #await client.send_file(chat.id, image_path, caption=message_text)
                                await client.send_message(chat.id, ".")
                                can_send_message = True
                            except (ChatWriteForbiddenError, PeerIdInvalidError):
                                try:
                                    # Попытка присоединиться к чату
                                    await client(JoinChannelRequest(chat))
                                    can_send_message = True
                                except Exception as join_error:
                                    print(f"Не удалось присоединиться к {chat.title}: {join_error}")
                                    can_send_message = False
                            
                            can_send_str = "Да" if can_send_message else "Нет"
                            
                            if can_send_str == "Да":
                                line = f"{link}\n"  
                                file.write(line)
                                print(line) 

                                # Динамическая задержка перед следующим отправлением сообщения
                                #delay = random.uniform(ran_interval_min, ran_interval_max)  # Задержка
                                #await asyncio.sleep(delay)

                        except Exception as e:
                            print(f"Ошибка при обработке чата {chat.title}: {e}")

with client:
    client.loop.run_until_complete(main())