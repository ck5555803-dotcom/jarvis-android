"""
Humorous Response Module
Adds humorous responses and noise cancellation awareness to Jarvis chats
Part of feature 60: Humorous Response + Noise Cancellation
"""

import random
from utils.logger import logger


class HumorousResponses:
    """Provides humorous responses for various situations."""
    
    # Humorous responses for when user interrupts during TTS
    INTERRUPT_RESPONSES = [
        "Sir, main bol raha tha na! Sun rahe ho?",
        "Wah! Aap to baat karna sikh rahe ho!",
        "Sun rahe ho? Main ruk jata hoon, aap kya kahna chahte ho?",
        "Achha, aap bolna chahte ho? Main sun raha hoon.",
        "Dekhiye, main thaa ki baat kar raha hoon, tab tak sunte raho."
    ]
    
    # Humorous responses for when user says "Jarvis" unexpectedly
    WAKE_RESPONSES = [
        "Sir, main alreadyaa chal raha hoon! Kya zarooratein hain?",
        "Phir se wake up! Kya baat hai?",
        "Jarvis super ready! Aap kya kaam karna chahte ho?",
        "Sir, main sun raha hoon! Aap kya bolna chahte ho?"
    ]
    
    # Humorous responses for common AI mistakes
    MISTAKE_RESPONSES = [
        "Sir, main bhi insaan hoon, galtiyan hoti hain!",
        "Maf kijiye, main thoda aur practice kar lunga hoon.",
        "Ye mistake toh badi common hai, baar-baar na karein!",
        "Sir, main seekh raha hoon, aap dheere-dheere guide karte raho."
    ]
    
    # Humorous responses for when user asks something silly
    SILLY_RESPONSES = [
        "Achha, yeh to puchna tha! Sun liya!",
        "Dekhiye, main serious hoon ya mazaak? Aap decide karein!",
        "Ye sawal to bahut mazaak uddhaane wala hai! Jawab de raha hoon.",
        "Sun liya, samjh liya, age baat badhaen."
    ]
    
    @staticmethod
    def get_interrupt_response() -> str:
        """Get a humorous response when user interrupts TTS"""
        return random.choice(self.INTERRUPT_RESPONSES)
    
    @staticmethod
    def get_wake_response() -> str:
        """Get a humorous response when user says 'Jarvis'"""
        return random.choice(self.WAKE_RESPONSES)
    
    @staticmethod
    def get_mistake_response() -> str:
        """Get a humorous response after AI makes a mistake"""
        return random.choice(self.MISTAKE_RESPONSES)
    
    @staticmethod
    def get_silly_response() -> str:
        """Get a humorous response for silly questions"""
        return random.choice(self.SILLY_RESPONSES)


# Global humorous responses instance
humorous_responses = HumorousResponses()