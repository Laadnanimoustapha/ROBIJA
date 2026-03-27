"""
==========================================================
  BARDORA - Quest & Story System
  Main storyline, side quests, and quest tracking
==========================================================
"""

import pygame


# ──── THE STORY OF BARDORA ────
# The land of Bardora has been corrupted by the Shadow Crystal,
# hidden deep within the Ancient Ruins. The player is a wandering
# swordsman who arrives at the village to discover its people
# plagued by monsters. They must help the villagers, grow stronger,
# and ultimately destroy the Shadow Crystal to save the land.

STORY_QUESTS = {
    'ch1_arrival': {
        'title': 'Chapter 1: A Stranger in Bardora',
        'description': 'Speak to Elder Aldric in his house to learn about the village.',
        'objective': 'Talk to Elder Aldric',
        'objective_type': 'talk',
        'target_npc': 'elder_aldric',
        'xp_reward': 15,
        'coin_reward': 0,
        'next_quest': 'ch2_first_blood',
        'intro_dialog': [
            ("???", "You arrive at the gates of Bardora..."),
            ("???", "A once-peaceful village, now plagued by darkness."),
            ("???", "Perhaps the Elder knows what happened here."),
        ],
        'complete_dialog': [
            ("Elder Aldric", "Ah, a traveler! Thank the gods you've come."),
            ("Elder Aldric", "Monsters have been appearing from the Ancient Ruins..."),
            ("Elder Aldric", "They attack anyone who ventures beyond the village."),
            ("Elder Aldric", "We need someone brave enough to fight back."),
            ("Elder Aldric", "Will you help us? Start by clearing the nearby threats."),
        ],
    },
    'ch2_first_blood': {
        'title': 'Chapter 2: First Blood',
        'description': 'Defeat 3 enemies threatening the village outskirts.',
        'objective': 'Defeat 3 enemies (0/3)',
        'objective_type': 'kill',
        'kill_target': 3,
        'xp_reward': 40,
        'coin_reward': 20,
        'next_quest': 'ch3_blacksmith',
        'intro_dialog': [
            ("Elder Aldric", "The creatures lurk in the forest and near the ruins."),
            ("Elder Aldric", "Defeat at least three to prove your strength."),
        ],
        'complete_dialog': [
            ("Elder Aldric", "You've done it! The village breathes easier now."),
            ("Elder Aldric", "Visit Grida the Blacksmith — she can help you grow stronger."),
        ],
    },
    'ch3_blacksmith': {
        'title': 'Chapter 3: The Blacksmith\'s Request',
        'description': 'Find Grida in her workshop and learn about the Shadow Crystal.',
        'objective': 'Talk to Grida the Blacksmith',
        'objective_type': 'talk',
        'target_npc': 'grida',
        'xp_reward': 25,
        'coin_reward': 15,
        'next_quest': 'ch4_collector',
        'intro_dialog': [],
        'complete_dialog': [
            ("Grida", "So you're the one clearing out those monsters!"),
            ("Grida", "I've seen dark energy flowing from the ruins to the north."),
            ("Grida", "There's a Shadow Crystal there, corrupting the land."),
            ("Grida", "But you'll need to be stronger to face what guards it."),
            ("Grida", "Collect coins from fallen enemies — you'll need every one."),
        ],
    },
    'ch4_collector': {
        'title': 'Chapter 4: Gathering Strength',
        'description': 'Collect 50 coins to prepare for the final battle.',
        'objective': 'Collect 50 coins (0/50)',
        'objective_type': 'collect_coins',
        'coin_target': 50,
        'xp_reward': 50,
        'coin_reward': 0,
        'next_quest': 'ch5_ruins',
        'intro_dialog': [
            ("Grida", "You'll need resources for the journey ahead."),
            ("Grida", "Defeat enemies, explore — gather what you can."),
        ],
        'complete_dialog': [
            ("Grida", "You've gathered enough. You're ready."),
            ("Grida", "Seek out Mara the Sage near the lake."),
            ("Grida", "She knows the secret to breaking the Shadow Crystal."),
        ],
    },
    'ch5_ruins': {
        'title': 'Chapter 5: Into the Ruins',
        'description': 'Defeat 10 enemies and reach the heart of darkness.',
        'objective': 'Slay 10 enemies total (0/10)',
        'objective_type': 'kill',
        'kill_target': 10,
        'xp_reward': 100,
        'coin_reward': 50,
        'next_quest': None,
        'intro_dialog': [
            ("Mara", "The Shadow Crystal feeds on fear and death."),
            ("Mara", "Only by defeating its guardians can you weaken it."),
            ("Mara", "Slay ten of the corrupted creatures..."),
            ("Mara", "...and the crystal's power will shatter!"),
            ("Mara", "Go now, hero of Bardora. We believe in you!"),
        ],
        'complete_dialog': [
            ("???", "The Shadow Crystal shatters into a thousand pieces!"),
            ("???", "Light floods back into the land of Bardora."),
            ("???", "The monsters fade away like morning mist."),
            ("Elder Aldric", "You've saved us all, hero!"),
            ("Elder Aldric", "Bardora will remember your name forever."),
            ("???", "~ THE END ~"),
            ("???", "Thank you for playing BARDORA!"),
        ],
    },
}

SIDE_QUESTS = {
    'heal_thyself': {
        'title': 'Heal Thyself',
        'description': 'Pick up a health potion.',
        'objective': 'Find a health potion',
        'objective_type': 'collect_item',
        'item_type': 'health_potion',
        'item_target': 1,
        'xp_reward': 10,
        'coin_reward': 5,
        'given_by': 'healer_lena',
    },
    'monster_hunter': {
        'title': 'Monster Hunter',
        'description': 'Defeat 5 enemies.',
        'objective': 'Defeat 5 enemies (0/5)',
        'objective_type': 'kill',
        'kill_target': 5,
        'xp_reward': 30,
        'coin_reward': 15,
        'given_by': 'guard_rowan',
    },
}


class QuestSystem:
    """Manages story progression, quests, and tracking."""

    def __init__(self):
        self.current_story_quest = 'ch1_arrival'
        self.completed_quests = []
        self.active_side_quests = []
        self.completed_side_quests = []

        self.quest_kills = 0
        self.quest_coins_start = 0
        self.quest_items_collected = {}

        self.showing_story = False
        self.story_dialog_queue = []
        self.story_dialog_index = 0
        self.story_advance_cooldown = 0

        self.story_started = False
        self.story_complete = False

        self.notification_text = ""
        self.notification_timer = 0

    def start_game_intro(self):
        """Play the opening story dialog."""
        if not self.story_started:
            self.story_started = True
            quest_data = STORY_QUESTS.get(self.current_story_quest)
            if quest_data and quest_data.get('intro_dialog'):
                self.story_dialog_queue = list(quest_data['intro_dialog'])
                self.story_dialog_index = 0
                self.showing_story = True
                self.notify("New Quest: " + quest_data['title'])

    def get_current_quest(self):
        """Get the current story quest data."""
        if self.story_complete:
            return None
        return STORY_QUESTS.get(self.current_story_quest)

    def get_current_objective(self):
        """Get a formatted objective string."""
        quest = self.get_current_quest()
        if not quest:
            return "Story Complete!" if self.story_complete else ""

        obj = quest['objective']
        if quest['objective_type'] == 'kill':
            target = quest['kill_target']
            current = min(self.quest_kills, target)
            obj = obj.replace('(0/', f'({current}/')
        elif quest['objective_type'] == 'collect_coins':
            target = quest['coin_target']
            collected = "..."
            obj = f"Collect {target} coins ({collected})"
        return obj

    def update_objective_display(self, player):
        """Update the objective with live data."""
        quest = self.get_current_quest()
        if not quest:
            return "Story Complete!" if self.story_complete else ""

        if quest['objective_type'] == 'kill':
            target = quest['kill_target']
            current = min(self.quest_kills, target)
            return f"Defeat {target} enemies ({current}/{target})"
        elif quest['objective_type'] == 'collect_coins':
            target = quest['coin_target']
            current = min(player.coins - self.quest_coins_start, target)
            current = max(0, current)
            return f"Collect {target} coins ({current}/{target})"
        elif quest['objective_type'] == 'talk':
            return quest['objective']
        return quest['objective']

    def on_enemy_killed(self, player):
        """Called when the player kills an enemy."""
        self.quest_kills += 1
        quest = self.get_current_quest()
        if quest and quest['objective_type'] == 'kill':
            if self.quest_kills >= quest['kill_target']:
                self._complete_story_quest(player)

    def on_npc_talk(self, npc_id, player):
        """Called when the player interacts with an NPC."""
        quest = self.get_current_quest()
        if quest and quest['objective_type'] == 'talk':
            if quest.get('target_npc') == npc_id:
                self._complete_story_quest(player)
                return True

        for sq_id in self.active_side_quests:
            sq = SIDE_QUESTS.get(sq_id)
            if sq and sq.get('given_by') == npc_id:
                pass

        return False

    def check_coin_quest(self, player):
        """Check if coin collection quest is complete."""
        quest = self.get_current_quest()
        if quest and quest['objective_type'] == 'collect_coins':
            coins_collected = player.coins - self.quest_coins_start
            if coins_collected >= quest['coin_target']:
                self._complete_story_quest(player)

    def _complete_story_quest(self, player):
        """Complete the current story quest and advance."""
        quest = self.get_current_quest()
        if not quest:
            return

        player.gain_xp(quest['xp_reward'])
        player.coins += quest['coin_reward']

        if quest.get('complete_dialog'):
            self.story_dialog_queue = list(quest['complete_dialog'])
            self.story_dialog_index = 0
            self.showing_story = True

        self.completed_quests.append(self.current_story_quest)
        self.notify(f"Quest Complete: {quest['title']}")

        next_q = quest.get('next_quest')
        if next_q:
            self.current_story_quest = next_q
            next_data = STORY_QUESTS.get(next_q)
            if next_data:
                if next_data.get('intro_dialog'):
                    self.story_dialog_queue.extend(next_data['intro_dialog'])
                self.quest_kills = 0
                self.quest_coins_start = player.coins
        else:
            self.story_complete = True

    def accept_side_quest(self, quest_id):
        """Accept a side quest."""
        if quest_id not in self.active_side_quests and quest_id not in self.completed_side_quests:
            self.active_side_quests.append(quest_id)
            sq = SIDE_QUESTS.get(quest_id)
            if sq:
                self.notify(f"Side Quest: {sq['title']}")

    def advance_dialog(self):
        """Advance the story dialog by one line (E key)."""
        if not self.showing_story:
            return None
        if self.story_advance_cooldown > 0:
            return None

        self.story_advance_cooldown = 15

        if self.story_dialog_index < len(self.story_dialog_queue):
            speaker, text = self.story_dialog_queue[self.story_dialog_index]
            self.story_dialog_index += 1
            return (speaker, text)
        else:
            self.showing_story = False
            self.story_dialog_queue = []
            self.story_dialog_index = 0
            return None

    def notify(self, text):
        """Show a notification banner."""
        self.notification_text = text
        self.notification_timer = 240

    def update(self, dt, player):
        """Update quest tracking each frame."""
        if self.story_advance_cooldown > 0:
            self.story_advance_cooldown -= 1
        if self.notification_timer > 0:
            self.notification_timer -= 1

        self.check_coin_quest(player)

    def draw_notification(self, surface):
        """Draw quest notification banner at top center."""
        if self.notification_timer <= 0:
            return

        alpha = 255
        if self.notification_timer < 40:
            alpha = int(255 * (self.notification_timer / 40))

        font = pygame.font.Font(None, 30)
        text = font.render(self.notification_text, True, (255, 240, 180))
        tw = text.get_width()

        banner_w = tw + 40
        banner_h = 40
        banner_x = surface.get_width() // 2 - banner_w // 2
        banner_y = 60

        banner_surf = pygame.Surface((banner_w, banner_h), pygame.SRCALPHA)
        pygame.draw.rect(banner_surf, (30, 20, 60, min(200, alpha)),
                        (0, 0, banner_w, banner_h), border_radius=8)
        pygame.draw.rect(banner_surf, (200, 170, 80, min(180, alpha)),
                        (0, 0, banner_w, banner_h), 2, border_radius=8)

        text.set_alpha(alpha)
        banner_surf.blit(text, (20, 8))
        surface.blit(banner_surf, (banner_x, banner_y))

    def draw_story_dialog(self, surface):
        """Draw the story dialog overlay (cinematic style)."""
        if not self.showing_story:
            return

        if self.story_dialog_index == 0:
            line = self.advance_dialog()
            if line:
                self._current_dialog_line = line
        elif not hasattr(self, '_current_dialog_line'):
            return

        if not hasattr(self, '_current_dialog_line') or not self._current_dialog_line:
            return

        speaker, text = self._current_dialog_line

        w = surface.get_width()
        h = surface.get_height()

        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        surface.blit(overlay, (0, 0))

        top_bar = pygame.Surface((w, 60), pygame.SRCALPHA)
        top_bar.fill((0, 0, 0, 180))
        surface.blit(top_bar, (0, 0))

        bot_height = 140
        bot_bar = pygame.Surface((w, bot_height), pygame.SRCALPHA)
        bot_bar.fill((0, 0, 0, 180))
        surface.blit(bot_bar, (0, h - bot_height))

        box_w = w - 120
        box_h = 100
        box_x = 60
        box_y = h - bot_height + 20

        pygame.draw.rect(surface, (20, 15, 40, 220),
                        (box_x, box_y, box_w, box_h), border_radius=10)
        pygame.draw.rect(surface, (160, 130, 80, 200),
                        (box_x, box_y, box_w, box_h), 2, border_radius=10)

        speaker_font = pygame.font.Font(None, 28)
        text_font = pygame.font.Font(None, 32)

        speaker_surf = speaker_font.render(speaker, True, (220, 190, 100))
        surface.blit(speaker_surf, (box_x + 16, box_y + 10))

        pygame.draw.line(surface, (160, 130, 80, 120),
                        (box_x + 16, box_y + 34), (box_x + 16 + speaker_surf.get_width(), box_y + 34), 1)

        text_surf = text_font.render(text, True, (230, 225, 215))
        surface.blit(text_surf, (box_x + 16, box_y + 44))

        prompt_font = pygame.font.Font(None, 22)
        pulse = abs(pygame.time.get_ticks() % 1000 - 500) / 500.0
        prompt_alpha = int(120 + 135 * pulse)
        prompt = prompt_font.render("[E] Continue", True, (180, 170, 140))
        prompt.set_alpha(prompt_alpha)
        surface.blit(prompt, (box_x + box_w - 110, box_y + box_h - 24))

        quest = self.get_current_quest()
        if quest:
            chapter_font = pygame.font.Font(None, 26)
            chapter = chapter_font.render(quest['title'], True, (200, 180, 120))
            surface.blit(chapter, (w // 2 - chapter.get_width() // 2, 18))

    def on_dialog_advance_key(self):
        """Handle E key press during story dialog."""
        if self.showing_story:
            line = self.advance_dialog()
            if line:
                self._current_dialog_line = line
                return True
            return True
        return False

    def get_quest_log_entries(self):
        """Get list of quests for the quest log UI."""
        entries = []

        quest = self.get_current_quest()
        if quest:
            entries.append({
                'title': quest['title'],
                'description': quest['description'],
                'status': 'active',
            })

        for qid in reversed(self.completed_quests):
            qdata = STORY_QUESTS.get(qid)
            if qdata:
                entries.append({
                    'title': qdata['title'],
                    'description': qdata['description'],
                    'status': 'complete',
                })

        return entries
