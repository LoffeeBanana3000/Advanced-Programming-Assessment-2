import tkinter as tk
from tkinter import messagebox
import requests
from PIL import Image, ImageTk
import io


# -------------------- DATA MODEL --------------------
class Pokemon:

    def __init__(self, data):
        self.name = data["name"].capitalize()
        self.id = data["id"]
        self.height = data["height"]
        self.weight = data["weight"]
        self.types = [t["type"]["name"].capitalize() for t in data["types"]]
        self.stats = {
            stat["stat"]["name"].capitalize(): stat["base_stat"]
            for stat in data["stats"]
        }
        self.sprite_url = data["sprites"]["front_default"]


# -------------------- API SERVICE --------------------
class PokemonAPI:

    BASE_URL = "https://pokeapi.co/api/v2/pokemon/"

    def fetch_pokemon(self, query):
        """Fetch Pokémon data by name or ID"""
        try:
            response = requests.get(self.BASE_URL + str(query).lower(), timeout=5)
            response.raise_for_status()
            return Pokemon(response.json())
        except requests.exceptions.RequestException:
            return None


# -------------------- GUI APPLICATION --------------------
class PokemonApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Pokémon Explorer")
        self.root.geometry("500x650")
        self.root.resizable(False, False)
        self.root.configure(bg="#f5f5f5")

        self.api = PokemonAPI()
        self.sprite_image = None  # Prevent garbage collection

        self.create_layout()

    def create_layout(self):
        """Create and arrange GUI components"""

        # Title
        title = tk.Label(
            self.root,
            text="Pokémon Explorer",
            font=("Segoe UI", 20, "bold"),
            bg="#f5f5f5",
            fg="#000000"
        )
        title.pack(pady=10)

        # Search Frame
        search_frame = tk.Frame(self.root, bg="#f5f5f5")
        search_frame.pack(pady=10)

        tk.Label(
            search_frame,
            text="Enter Pokémon name or ID:",
            font=("Segoe UI", 10),
            bg="#f5f5f5"
        ).pack()

        self.entry = tk.Entry(search_frame, width=30)
        self.entry.pack(pady=5)

        tk.Button(
            search_frame,
            text="Search",
            width=15,
            command=self.search_pokemon
        ).pack(pady=5)

        # Sprite Display
        self.sprite_label = tk.Label(self.root, bg="#f5f5f5")
        self.sprite_label.pack(pady=10)

        # Info Display
        self.info_text = tk.Text(
            self.root,
            width=55,
            height=18,
            font=("Consolas", 10),
            state="disabled"
        )
        self.info_text.pack(padx=10, pady=10)

    def search_pokemon(self):
        """Handle Pokémon search"""

        query = self.entry.get().strip()
        if not query:
            messagebox.showwarning("Input Error", "Please enter a Pokémon name or ID.")
            return

        pokemon = self.api.fetch_pokemon(query)

        if pokemon:
            self.display_pokemon(pokemon)
        else:
            messagebox.showerror("Not Found", "Pokémon not found or network error.")

    def display_pokemon(self, pokemon):
        """Display Pokémon details"""

        self.display_sprite(pokemon.sprite_url)

        info = (
            f"Name: {pokemon.name}\n"
            f"ID: {pokemon.id}\n"
            f"Type(s): {', '.join(pokemon.types)}\n"
            f"Height: {pokemon.height}\n"
            f"Weight: {pokemon.weight}\n\n"
            f"Base Stats:\n"
        )

        for stat, value in pokemon.stats.items():
            info += f"  {stat}: {value}\n"

        self.info_text.config(state="normal")
        self.info_text.delete("1.0", tk.END)
        self.info_text.insert(tk.END, info)
        self.info_text.config(state="disabled")

    def display_sprite(self, url):
        """Fetch and display Pokémon sprite"""

        try:
            image_data = requests.get(url, timeout=5).content
            image = Image.open(io.BytesIO(image_data)).resize((150, 150))
            self.sprite_image = ImageTk.PhotoImage(image)
            self.sprite_label.config(image=self.sprite_image)
        except:
            self.sprite_label.config(image="")


# -------------------- MAIN --------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = PokemonApp(root)
    root.mainloop()
