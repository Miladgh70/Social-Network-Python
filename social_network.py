"""
-------------------------------------------------------------
Name: Milad Gheliji
Date: 12/05/25
Assignment: Final Project - Simple Social Network
Description:
    This program simulates a very simple social network
    application using a graph-like data structure.

    Each person in the network is represented by a Profile
    object that stores:
        - name
        - email
        - phone number

    The SocialNetwork class manages:
        - profiles (vertices)
        - friendships (edges in an undirected graph)

    Supported operations (CRUD):
        C - Create:
            * Add a new profile
            * Add a friendship between two profiles
        R - Read:
            * View information of a profile
            * Search profiles by name (simple search)
            * List all profiles
            * Show the friend list for a profile
        U - Update:
            * Edit/update a profile (name, email, phone)
            * Update friend list by adding/removing friends
        D - Delete:
            * Delete a profile from the network
            * Remove a friendship between two profiles

    The program runs a simple text-based menu in main()
    to demonstrate and test these features.
-------------------------------------------------------------
"""


# -------------------------------------------------------------
# Profile class: represents a user in the social network
# -------------------------------------------------------------
class Profile:
    """
    A simple profile for each person in the social network.
    """

    def __init__(self, name: str, email: str, phone: str):
        self.name = name
        self.email = email
        self.phone = phone

    def update(self, new_name: str | None = None,
               new_email: str | None = None,
               new_phone: str | None = None) -> None:
        """
        Update fields of the profile if new values are provided.
        """
        if new_name:
            self.name = new_name
        if new_email:
            self.email = new_email
        if new_phone:
            self.phone = new_phone

    def __str__(self) -> str:
        """
        String version of the profile, good for printing.
        """
        return f"Name: {self.name}\nEmail: {self.email}\nPhone: {self.phone}"


# -------------------------------------------------------------
# SocialNetwork class: uses a graph-like structure internally
# -------------------------------------------------------------
class SocialNetwork:
    """
    SocialNetwork stores profiles and friendships.

    Internally:
        - self._profiles: maps profile name -> Profile object
        - self._friendships: maps profile name -> set of friend names

    Friendships are undirected:
        If A is friend with B, then B is friend with A.
    """

    def __init__(self):
        # All profiles (like vertices in a graph)
        self._profiles: dict[str, Profile] = {}

        # Friendships (adjacency list for an undirected graph)
        self._friendships: dict[str, set[str]] = {}

    # ---------------------- CREATE ---------------------------

    def add_profile(self, name: str, email: str, phone: str) -> bool:
        """
        Create/Add a new profile to the network.
        Returns True if added, False if profile already exists.
        """
        if name in self._profiles:
            return False  # already exists

        profile = Profile(name, email, phone)
        self._profiles[name] = profile
        self._friendships[name] = set()
        return True

    def add_friendship(self, name1: str, name2: str) -> bool:
        """
        Create a friendship (edge) between two existing profiles.
        Returns True if successful, False if something is wrong.
        """
        if name1 not in self._profiles or name2 not in self._profiles:
            return False
        if name1 == name2:
            return False  # cannot friend yourself

        # Add each other to their friend sets (undirected)
        self._friendships[name1].add(name2)
        self._friendships[name2].add(name1)
        return True

    # ---------------------- READ -----------------------------

    def get_profile(self, name: str) -> Profile | None:
        """
        Read/Get a profile by name.
        Returns the Profile or None if not found.
        """
        return self._profiles.get(name)

    def list_profiles(self) -> list[str]:
        """
        Return a list of all profile names.
        """
        return list(self._profiles.keys())

    def search_profiles(self, query: str) -> list[Profile]:
        """
        Simple search: return profiles whose name contains the query
        (case-insensitive).
        """
        query_lower = query.lower()
        results = []
        for p in self._profiles.values():
            if query_lower in p.name.lower():
                results.append(p)
        return results

    def get_friends(self, name: str) -> list[str]:
        """
        Return the list of friend names for a given profile.
        """
        if name not in self._friendships:
            return []
        return sorted(self._friendships[name])

    # ---------------------- UPDATE ---------------------------

    def update_profile(self, old_name: str,
                       new_name: str | None = None,
                       new_email: str | None = None,
                       new_phone: str | None = None) -> bool:
        """
        Update a profile's info. Also handles renaming in the
        friendships structure if the name changes.
        Returns True if updated, False if profile not found.
        """
        profile = self._profiles.get(old_name)
        if not profile:
            return False

        # If name is changing, we need to move keys in dictionaries
        if new_name and new_name != old_name:
            if new_name in self._profiles:
                # can't rename to an existing name
                return False

            # Update the profile object first
            profile.update(new_name=new_name,
                           new_email=new_email,
                           new_phone=new_phone)

            # Move from old_name to new_name in profiles dict
            self._profiles[new_name] = profile
            del self._profiles[old_name]

            # Move friendships adjacency list to new key
            self._friendships[new_name] = self._friendships[old_name]
            del self._friendships[old_name]

            # Update all friend sets (replace old_name with new_name)
            for friends in self._friendships.values():
                if old_name in friends:
                    friends.remove(old_name)
                    friends.add(new_name)

        else:
            # Name is not changing, just update rest
            profile.update(new_email=new_email, new_phone=new_phone)

        return True

    # ---------------------- DELETE ---------------------------

    def delete_profile(self, name: str) -> bool:
        """
        Delete a profile from the network (vertex removal).
        Also removes this profile from all friend lists.
        Returns True if removed, False if not found.
        """
        if name not in self._profiles:
            return False

        # Remove this profile from friends' sets
        for friend in list(self._friendships[name]):
            self._friendships[friend].discard(name)

        # Remove from internal dicts
        del self._profiles[name]
        del self._friendships[name]
        return True

    def remove_friendship(self, name1: str, name2: str) -> bool:
        """
        Remove friendship (edge) between two profiles.
        Returns True if removed, False if something is wrong.
        """
        if name1 not in self._profiles or name2 not in self._profiles:
            return False

        removed = False
        if name2 in self._friendships.get(name1, set()):
            self._friendships[name1].remove(name2)
            removed = True
        if name1 in self._friendships.get(name2, set()):
            self._friendships[name2].remove(name1)
            removed = True
        return removed


# -------------------------------------------------------------
# Helper functions for the text menu (UI layer)
# -------------------------------------------------------------

def print_menu() -> None:
    """
    Print the main menu options for the user.
    """
    print("\n========== Simple Social Network ==========")
    print("1. Add profile")
    print("2. View profile")
    print("3. Update profile")
    print("4. Delete profile")
    print("5. Add friendship")
    print("6. Remove friendship")
    print("7. List all profiles")
    print("8. Show friends of a profile")
    print("9. Search profiles by name")
    print("0. Exit")
    print("===========================================")


def main():
    """
    Main function: creates a SocialNetwork object and
    runs a simple loop to interact with the user.
    """
    network = SocialNetwork()

    # Optional: pre-add some profiles to play with
    # (You can comment this out if you don't want sample data)
    network.add_profile("Alice", "alice@example.com", "111-111-1111")
    network.add_profile("Bob", "bob@example.com", "222-222-2222")
    network.add_profile("Charlie", "charlie@example.com", "333-333-3333")
    network.add_friendship("Alice", "Bob")
    network.add_friendship("Alice", "Charlie")

    while True:
        print_menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            # Add profile
            name = input("Enter name: ").strip()
            email = input("Enter email: ").strip()
            phone = input("Enter phone: ").strip()

            if network.add_profile(name, email, phone):
                print("Profile added successfully.")
            else:
                print("A profile with that name already exists.")

        elif choice == "2":
            # View profile
            name = input("Enter profile name to view: ").strip()
            profile = network.get_profile(name)
            if profile:
                print("\n--- Profile Info ---")
                print(profile)
                print("--------------------")
            else:
                print("Profile not found.")

        elif choice == "3":
            # Update profile
            old_name = input("Enter the current name of the profile: ").strip()
            print("Leave a field blank if you do NOT want to change it.")
            new_name = input("Enter new name (optional): ").strip()
            new_email = input("Enter new email (optional): ").strip()
            new_phone = input("Enter new phone (optional): ").strip()

            # Convert empty strings to None
            new_name = new_name if new_name else None
            new_email = new_email if new_email else None
            new_phone = new_phone if new_phone else None

            if network.update_profile(old_name, new_name, new_email, new_phone):
                print("Profile updated successfully.")
            else:
                print("Update failed. Maybe profile not found or new name already in use.")

        elif choice == "4":
            # Delete profile
            name = input("Enter profile name to delete: ").strip()
            if network.delete_profile(name):
                print("Profile deleted successfully.")
            else:
                print("Profile not found.")

        elif choice == "5":
            # Add friendship
            name1 = input("Enter first profile name: ").strip()
            name2 = input("Enter second profile name: ").strip()
            if network.add_friendship(name1, name2):
                print("Friendship added successfully.")
            else:
                print("Could not add friendship. Check names or if they already exist.")

        elif choice == "6":
            # Remove friendship
            name1 = input("Enter first profile name: ").strip()
            name2 = input("Enter second profile name: ").strip()
            if network.remove_friendship(name1, name2):
                print("Friendship removed successfully.")
            else:
                print("Could not remove friendship. Check if they are actually friends.")

        elif choice == "7":
            # List all profiles
            profiles = network.list_profiles()
            if profiles:
                print("\nAll profiles in the network:")
                for p in sorted(profiles):
                    print(" -", p)
            else:
                print("No profiles in the network yet.")

        elif choice == "8":
            # Show friends of a profile
            name = input("Enter profile name: ").strip()
            friends = network.get_friends(name)
            if not friends:
                print("No friends found, or profile does not exist.")
            else:
                print(f"Friends of {name}:")
                for f in friends:
                    print(" -", f)

        elif choice == "9":
            # Search profiles
            query = input("Enter search text for names: ").strip()
            results = network.search_profiles(query)
            if results:
                print(f"Profiles matching '{query}':")
                for p in results:
                    print(" -", p.name)
            else:
                print("No profiles matched your search.")

        elif choice == "0":
            print("Exiting the social network. Goodbye!")
            break

        else:
            print("Invalid choice. Please enter a number from the menu.")


if __name__ == "__main__":
    main()
