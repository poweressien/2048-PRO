from accounts.models import Achievement, UserAchievement


class GameService:

    @staticmethod
    def validate_score(board, claimed_score):
        """
        Basic server-side score sanity check.
        Max theoretical score per tile merge scales with tile value.
        """
        if claimed_score < 0:
            return False
        if not board:
            return True
        max_tile = max(max(row) for row in board) if board else 0
        # Very rough upper bound: can't score more than ~10M in reasonable play
        if claimed_score > 50_000_000:
            return False
        return True

    @staticmethod
    def check_achievements(user, profile, highest_tile, score):
        """Check and award any newly unlocked achievements."""
        new_achievements = []
        all_achievements = Achievement.objects.filter(is_active=True)
        already_unlocked = set(
            UserAchievement.objects.filter(user=user).values_list('achievement_id', flat=True)
        )

        for ach in all_achievements:
            if ach.id in already_unlocked:
                continue

            unlocked = False
            t = ach.achievement_type
            v = ach.requirement_value

            if t == 'tile' and highest_tile >= v:
                unlocked = True
            elif t == 'score' and score >= v:
                unlocked = True
            elif t == 'games' and profile.total_games >= v:
                unlocked = True
            elif t == 'merges' and profile.total_merges >= v:
                unlocked = True

            if unlocked:
                UserAchievement.objects.create(user=user, achievement=ach)
                if ach.coin_reward > 0:
                    profile.add_coins(ach.coin_reward, f'Achievement: {ach.name}')
                new_achievements.append(ach)

        return new_achievements

    @staticmethod
    def compute_possible_moves(board):
        """Check if any moves are possible on the board."""
        size = len(board)
        for r in range(size):
            for c in range(size):
                if board[r][c] == 0:
                    return True
                if c < size - 1 and board[r][c] == board[r][c+1]:
                    return True
                if r < size - 1 and board[r][c] == board[r+1][c]:
                    return True
        return False
