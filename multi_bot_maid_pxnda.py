from core.bot import Bot
from commands.use_skill_cmd import UseSkillCmd
from commands.join_map_cmd import JoinMapCmd
import asyncio
import time
import sys
from colorama import Fore


ACCOUNTS = [
    {"username": "a", "password": "1", "server": "safiria", "name": "arach", "delay": 0.5},
    {"username": "b", "password": "2", "server": "safiria", "name": "loo", "delay": 0.5},
    {"username": "c", "password": "3", "server": "safiria", "name": "lr", "delay": 0.5},
    {"username": "d", "password": "4", "server": "safiria", "name": "qcm", "delay": 0.5},
    {"username": "e", "password": "5", "server": "safiria", "name": "sc", "delay": 0.5},
    {"username": "f", "password": "6", "server": "safiria", "name": "lc", "delay": 0.5},
    {"username": "g", "password": "7", "server": "safiria", "name": "ap", "delay": 0.5},
    {"username": "h", "password": "8", "server": "safiria", "name": "vdk", "delay": 0.5},
]


MAID_MASTERS = ["pxndameong","vaza","freezer cool","marbas","japan wolf","t0kata", "temen", "yvental", "lietxh", "piw","d", "grosser helix", "itu", "jack d", "donet", "bobon","naufalrd"]
KANDANG_MAP = "yulgar"
KANDANG_ROOM = 1998

MAID_START_CMD = "pxn start secret all"
MAID_STOP_CMD = "pxn stop maid"

MAID_START_MSG = "I'll goto and assist you, Master"
MAID_STOP_MSG = "See you, Master"
MAID_JOIN_CMD = "pxn join"
MAID_JOIN_MSG = "Alright! Please go overthere in 10 sec"

RELOG_DELAY = 60

async def run_maid_bot(config):
    username = config["username"]
    password = config["password"]
    server = config["server"]
    bot_name = config["name"]
    skill_delay = config["delay"]

    def log(message):
        print(f"[{bot_name}] {message}", flush=True)


    bot = Bot(
        showLog=True,
        cmdDelay=1000,
        showChat=True,
        isScriptable=True,
        autoRelogin=True,
        restartOnAFK=False,
        weeklydoom=True,
        maidMasters=MAID_MASTERS,
        resetMap=KANDANG_MAP,
        resetRoom=KANDANG_ROOM,
        maidStartCmd=MAID_START_CMD,
        maidStopCmd=MAID_STOP_CMD,
        maidStartMsg=MAID_START_MSG,
        maidStopMsg=MAID_STOP_MSG,
        maidJoinCmd=MAID_JOIN_CMD,
        botNickname=bot_name
    )
    

    bot.set_login_info(username, password, server)
    

    async def maid_handler(command):
        bot = command.bot

        async def activate_maid(master):
            await asyncio.sleep(1)
            if MAID_START_MSG:
                bot.write_message(f"%xt%zm%message%{bot.areaId}%{MAID_START_MSG}%zone%")
            bot.is_maid_active = True
            bot.maid_master = master
            bot.maid_pxnda = master
            log(f"Maid mode activated for {master}")

        async def stop_maid():
            await asyncio.sleep(1)
            if MAID_STOP_MSG:
                bot.write_message(f"%xt%zm%message%{bot.areaId}%{MAID_STOP_MSG}%zone%")
            await bot.reset_maid_mode()

        def chat_callback(msg):
            if "chatm" not in msg.lower(): return
            parts = msg.split('%')
            if len(parts) < 6: return
            

            raw_text = parts[4].lower()
            sender = parts[5].strip()
            

            is_master = any(sender.lower() == m.lower() for m in MAID_MASTERS)
            if not is_master: return
            

            text = raw_text
            if "~" in text:
                text = text.split("~", 1)[1]
            text = text.strip()
            

            if text.startswith("pxn start"):
                targets = text.replace("pxn start", "").strip().split()
                if not targets: return
                

                if "secret all" in targets or bot.bot_nickname.lower() in [t.strip() for t in targets]:
                    asyncio.create_task(activate_maid(sender))
            

            elif text.startswith("pxn stop") and sender == bot.maid_master:
                targets = text.replace("pxn stop", "").strip().split()
                if "maid" in targets or bot.bot_nickname.lower() in [t.strip() for t in targets]:
                    asyncio.create_task(stop_maid())
                

            elif text.startswith(MAID_JOIN_CMD.lower()):
                cmd_data = text.split(MAID_JOIN_CMD.lower(), 1)[1].strip()
                if "-" in cmd_data:
                    try:
                        target_map, target_room = cmd_data.split("-", 1)
                        async def do_join():

                            if MAID_JOIN_MSG:
                                bot.write_message(f"%xt%zm%message%{bot.areaId}%{MAID_JOIN_MSG}%zone%")
                            

                            join_cmd = JoinMapCmd(target_map.strip(), int(target_room.strip()))
                            await join_cmd.execute(bot, command)
                            log(f"Joining {target_map}-{target_room} requested by {sender}")
                            

                            await asyncio.sleep(13)
                            

                            await activate_maid(sender)
                            
                        asyncio.create_task(do_join())
                    except: pass
                    

            elif text == "pxn copy on" and getattr(bot, "maid_master", None) and sender == bot.maid_master:
                async def do_copy_on():
                    await asyncio.sleep(1)
                    bot.is_copy_walk = True
                    bot.write_message(f"%xt%zm%message%{bot.areaId}%Haha Lets Copy You Master!%zone%")
                    log("Copy walk mode activated")
                asyncio.create_task(do_copy_on())
            elif text == "pxn copy off" and getattr(bot, "maid_master", None) and sender == bot.maid_master:
                async def do_copy_off():
                    await asyncio.sleep(1)
                    bot.is_copy_walk = False
                    bot.write_message(f"%xt%zm%message%{bot.areaId}%Huft, Not Copying You Anymore, Master!%zone%")
                    log("Copy walk mode deactivated")
                asyncio.create_task(do_copy_off())

        def server_response_handler(msg):

            if "Server Shutdown in 10 Seconds" in msg:
                log(Fore.RED + "⚠️ SERVER SHUTDOWN DETECTED! Restarting..." + Fore.WHITE)
                bot.stop_bot()
            

            elif "Room join failed" in msg:
                log(Fore.RED + "⚠️ GAGAL MASUK ROOM! ROOM FULL KANG" + Fore.WHITE)
                bot.is_joining_map = False


            elif "uotls" in msg and getattr(bot, "is_copy_walk", False) and getattr(bot, "maid_master", None):
                try:
                    parts = msg.split('%')
                    if len(parts) >= 6:
                        username = parts[4]
                        if username.lower() == bot.maid_master.lower() and "tx:" in msg and "ty:" in msg:
                            movement = parts[5]
                            tx = None
                            ty = None
                            sp = 8
                            for m in movement.split(','):
                                if ':' in m:
                                    k, v = m.split(':', 1)
                                    if k == "tx": tx = int(v)
                                    elif k == "ty": ty = int(v)
                                    elif k == "sp": sp = int(v)
                            if tx is not None and ty is not None:
                                asyncio.create_task(bot.walk_to(tx, ty, sp))
                except Exception:
                    pass

        bot.subscribe(chat_callback)
        bot.subscribe(server_response_handler)

        try:
            if getattr(bot, 'weeklydoom', False):

                while not bot.areaId:
                    await asyncio.sleep(0.5)
                await asyncio.sleep(2)
                
                has_enough, _ = bot.player.isInInventory("Gear of Doom", 3, ">=")
                if has_enough:
                    log("Executing Weekly Doom (Quest 3076)...")
                    bot.accept_quest(3076)
                    await asyncio.sleep(1.5)
                    bot.turn_in_quest(3076)
                    await asyncio.sleep(2)

            async def join_initial_map():
                log(f"Joining {KANDANG_MAP}-{KANDANG_ROOM} (Kandang)...")
                await asyncio.sleep(3)
                join_cmd = JoinMapCmd(KANDANG_MAP, KANDANG_ROOM)
                await join_cmd.execute(bot, command)
                
            await join_initial_map()
            
            last_goto_time = 0
            goto_delay = 2.0
            

            skill_cmd = UseSkillCmd()
            

            async def maid_loop():
                nonlocal last_goto_time
                while command.bot.is_client_connected:
                    if command.bot.is_maid_active and command.bot.maid_master:
                        current_time = time.time()
                        

                        master_in_cell = (command.bot.followed_player_cell is not None and 
                                         str(command.bot.followed_player_cell).lower() == str(command.bot.player.CELL).lower())


                        if not master_in_cell:
                            if current_time - last_goto_time >= goto_delay:


                                if command.bot.player.IS_IN_COMBAT:
                                    log("Master moved or not in cell while in combat. Trying to drop combat...")
                                    command.bot.write_message("%xt%zm%cmd%1%untarget%")
                                    command.bot.write_message("%xt%zm%cancelTarget%1%")
                                    command.bot.write_message("%xt%zm%cancelAutoAttack%1%")
                                    command.bot.jump_cell("Enter", "Spawn")
                                    await command.bot.ensure_leave_from_combat(sleep_ms=1500)
                                
                                command.bot.write_message(f"%xt%zm%cmd%1%goto%{command.bot.maid_master}%")
                                last_goto_time = current_time
                        

                        if master_in_cell:

                            monsters = [m for m in command.bot.monsters if str(m.frame).lower() == str(command.bot.player.CELL).lower() and m.is_alive]
                            if monsters and command.bot.canuseskill:

                                for skill_index in range(5):

                                    if command.bot.followed_player_cell is None or \
                                       str(command.bot.followed_player_cell).lower() != str(command.bot.player.CELL).lower():
                                        break
                                        
                                    skill = skill_cmd.createSkill(skill_index)
                                    await skill.execute(command.bot, command)
                                    await asyncio.sleep(skill_delay)
                    

                    if not command.bot.is_maid_active:
                        command.bot.is_copy_walk = False
                        if command.bot.maid_master:
                            log("Maid deactivated, returning to base.")
                            command.bot.maid_master = None
                            await join_initial_map()
                    
                    await asyncio.sleep(0.5)
            

            maid_task = asyncio.create_task(maid_loop())
            

            while command.bot.is_client_connected:
                await asyncio.sleep(0.1)
                
        except Exception as e:
            log(f"Error in maid handler: {e}")
            raise
    
    log(f"Starting bot for {username}...")

    bot.auto_relogin = False
    await bot.start_bot(maid_handler)

async def run_maid_bot_with_relog(config):
    """Wrapper yang otomatis relog ulang setiap kali bot disconnect."""
    bot_name = config["name"]
    attempt = 0
    while True:
        attempt += 1
        print(f"[{bot_name}] Attempt #{attempt}: Starting bot...", flush=True)
        try:
            await run_maid_bot(config)
        except Exception as e:
            print(f"[{bot_name}] Bot error: {e}", flush=True)
        print(f"[{bot_name}] Bot stopped / disconnected. Relog dalam {RELOG_DELAY} detik...", flush=True)
        await asyncio.sleep(RELOG_DELAY)

async def main():
    print(f"Launching {len(ACCOUNTS)} bots...", flush=True)
    tasks = []
    for config in ACCOUNTS:

        task = asyncio.create_task(run_maid_bot_with_relog(config))
        tasks.append(task)

        await asyncio.sleep(3)
    
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nAll bots stopped by user", flush=True)
    except Exception as e:
        print(f"Critical error: {e}", flush=True)
