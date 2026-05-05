from taskiq_redis import ListQueueBroker

from config.settings import settings

broker = ListQueueBroker(url=settings.REDIS_URL)
