from core.bot import Bot
from core.commands import Command
from abstracts.base_command import BaseCommand
from model import Monster
import asyncio

class UseSkillCmd(BaseCommand):
    
    skip_delay = True
    
    def __init__(self, index: int = 0, target_monsters: str = "*"):
        self.index = index
        self.target_monsters = target_monsters
    
    def createSkill(self, index: int, target_monsters: str = "*"):
        if target_monsters == "*":
            target_monsters = self.target_monsters
        return UseSkillCmd(index=index, target_monsters=target_monsters)
    
    async def execute(self, bot: Bot, cmd: Command):
        await cmd.use_skill(self.index, self.target_monsters)
        
    def to_string(self):
        return None
