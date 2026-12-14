"""Search by game name or open a ProtonDB page by exact Steam App ID."""
from ulauncher.api import Extension, Result, effects

from protondb_api import app_url, is_appid, lookup_tiers, search_steam, search_url


def link_action():
    return {"open": {"name": "Open in ProtonDB"}}


class ProtonDBSearch(Extension):
    def on_input(self, query, trigger_id):
        query = query.strip()
        if not query:
            yield [Result(name="Enter a Steam App ID" if trigger_id == "appid" else "Enter a game name")]
            return
        if trigger_id == "appid":
            if not is_appid(query):
                yield [Result(name="Enter a valid Steam App ID", description="Example: appid 12210")]
                return
            yield [Result(name=f"Open App ID {query}", description=app_url(query), actions=link_action())]
            return

        fallback = Result(
            name="Search on ProtonDB",
            description=search_url(query),
            actions=link_action(),
        )
        try:
            games = search_steam(query, self.result_limit())
        except (OSError, ValueError):
            fallback.name = "Steam search unavailable · open ProtonDB"
            yield [fallback]
            return

        if not games:
            fallback.name = "No Steam matches · search ProtonDB"
            yield [fallback]
            return

        # Show usable links immediately; compatible tiers can arrive afterwards.
        yield self.game_rows(games, {})
        tiers = lookup_tiers(appid for appid, _ in games)
        if tiers:
            yield self.game_rows(games, tiers)

    @staticmethod
    def game_rows(games, tiers):
        results = []
        for appid, name in games:
            tier = tiers.get(appid)
            results.append(Result(
                name=f"[{tier}] {name}" if tier else name,
                description=app_url(appid),
                actions=link_action(),
            ))
        return results

    def result_limit(self):
        try:
            return max(1, min(5, int(self.preferences.get("search_results", 5))))
        except (TypeError, ValueError):
            return 5

    def on_result_activation(self, action_id, result):
        if action_id == "open" and result.description.startswith("https://www.protondb.com/"):
            return effects.open(result.description)
        return effects.do_nothing()


if __name__ == "__main__":
    ProtonDBSearch().run()
