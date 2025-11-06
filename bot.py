import os
import random
import re
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

class Roll:
    def __init__(self, dice_str, flag=None):
        # Parse dice_str: e.g., 2d20+6 or 1d20-3
        match = re.match(r'(\d+)d(\d+)([+-]\d+)?', dice_str)
        if not match:
            raise ValueError(f"Invalid dice format: {dice_str}")
        self.num_dice = int(match.group(1))
        self.sides = int(match.group(2))
        self.modifier_str = match.group(3) or '+0'
        self.modifier = int(self.modifier_str)
        self.flag = flag  # 'advantage' or 'disadvantage' or None
        self.dice_str = dice_str

    def perform_roll(self):
        rolls = []
        for _ in range(self.num_dice):
            roll = random.randint(1, self.sides)
            rolls.append(roll)

        # Apply advantage/disadvantage if flag and sides == 20
        extra_info = ""
        if self.flag and self.sides == 20 and self.num_dice == 1:
            second_roll = random.randint(1, 20)
            if self.flag == 'advantage':
                chosen = max(rolls[0], second_roll)
                rolls = [chosen]
                extra_info = f" (rolled {rolls[0]} and {second_roll}, took {chosen})"
            else:  # disadvantage
                chosen = min(rolls[0], second_roll)
                rolls = [chosen]
                extra_info = f" (rolled {rolls[0]} and {second_roll}, took {chosen})"

        total = sum(rolls) + self.modifier
        roll_str = ', '.join(str(r) for r in rolls)
        result = f"{self.dice_str}: {roll_str}{extra_info} + {self.modifier} = {total}"
        return result

async def roll(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("Usage: /roll <dice> [dice] ...\nExample: /roll -d 1d20+3")
        return

    results = []
    i = 0
    while i < len(context.args):
        arg = context.args[i]
        if arg == '-d':
            # Set disadvantage for next dice
            if i + 1 < len(context.args):
                i += 1
                next_arg = context.args[i]
                try:
                    roll_obj = Roll(next_arg, flag='disadvantage')
                    results.append(roll_obj.perform_roll())
                except ValueError as e:
                    results.append(str(e))
            else:
                results.append("Invalid: -d without following dice")
        elif arg == '-a':
            # Set advantage for next dice
            if i + 1 < len(context.args):
                i += 1
                next_arg = context.args[i]
                try:
                    roll_obj = Roll(next_arg, flag='advantage')
                    results.append(roll_obj.perform_roll())
                except ValueError as e:
                    results.append(str(e))
            else:
                results.append("Invalid: -a without following dice")
        else:
            # Regular dice roll
            try:
                roll_obj = Roll(arg)
                results.append(roll_obj.perform_roll())
            except ValueError as e:
                results.append(str(e))
        i += 1

    await update.message.reply_text('\n'.join(results))

def main():
    token = os.getenv('TOKEN')
    if not token:
        print("Please set the TOKEN environment variable")
        return

    application = Application.builder().token(token).build()

    application.add_handler(CommandHandler("roll", roll))

    application.run_polling()

if __name__ == '__main__':
    main()
