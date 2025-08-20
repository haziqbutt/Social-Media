import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Thread, Message

User = get_user_model()

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        if self.scope["user"].is_anonymous:
            await self.close()
            return
        other_username = self.scope['url_route']['kwargs']['username']
        self.other_user = await self.get_user(other_username)
        if not self.other_user:
            await self.close(); return
        self.thread = await self.get_thread(self.scope["user"], self.other_user)
        self.room_group_name = f"thread_{self.thread.id}"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        data = json.loads(text_data or '{}')
        body = data.get('message', '').strip()
        if not body:
            return
        msg = await self.create_message(self.thread.id, self.scope["user"].id, body)
        await self.channel_layer.group_send(self.room_group_name, {
            'type': 'chat.message',
            'message': body,
            'sender': self.scope["user"].username,
            'created_at': msg.created_at.isoformat(),
        })

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event))

    @database_sync_to_async
    def get_user(self, username):
        try: return User.objects.get(username=username)
        except User.DoesNotExist: return None

    @database_sync_to_async
    def get_thread(self, u1, u2):
        return Thread.get_or_create_between(u1, u2)

    @database_sync_to_async
    def create_message(self, thread_id, sender_id, body):
        return Message.objects.create(thread_id=thread_id, sender_id=sender_id, body=body)
