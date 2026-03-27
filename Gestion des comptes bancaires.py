class Client:
    def __init__(self, numero, nom, prenom):
        self.numero = numero
        self.nom = nom
        self.prenom = prenom

    def __repr__(self):
        return f"N° Compte: {self.numero} | Nom: {self.nom} | Prénom: {self.prenom}"

agence = []

def afficher_clients():
    print("\n--- Liste des clients mise à jour ---")
    if not agence:
        print("Aucun client dans l'agence.")
    else:
        for client in agence:
            print(client) 
    print("-------------------------------------")


print("Veuillez ajouter 3 clients initiaux.")

for i in range(3): 
    print(f"\nSaisie du client {i+1}:")
    num = input("Numéro de compte : ")
    nom = input("Nom du client : ")
    prenom = input("Prénom du client : ")
    nouveau_client = Client(num, nom, prenom)
    agence.append(nouveau_client)

print("\n################ MENU ################")
print("1. Ajouter un nouveau client")
print("2. Supprimer un client")
print("3. Modifier les informations d’un client")
print("######################################")

choix = input("Choisissez le numéro de l'opération voulue : ") 

if choix == '1':    
    print("\n--- Ajout d'un nouveau client ---")
    num = input("Numéro de compte : ")
    nom = input("Nom du client : ")
    prenom = input("Prénom du client : ")
    agence.append(Client(num, nom, prenom))

elif choix == '2':

    print("\n--- Suppression d'un client ---")
    num_a_supprimer = input("Entrez le numéro de compte du client à supprimer : ")
    trouve = False
    for client in agence:
        if client.numero == num_a_supprimer:
            agence.remove(client)
            print("Client supprimé avec succès.")
            trouve = True
            break   
    if not trouve:
        print("Aucun client trouvé avec ce numéro.")

elif choix == '3':

    print("\n--- Modification d'un client ---")
    num_a_modifier = input("Entrez le numéro de compte du client à modifier : ")
    trouve = False
    for client in agence:
        if client.numero == num_a_modifier:
            print(f"Client trouvé : {client.nom} {client.prenom}")
            
            client.nom = input("Nouveau nom : ")
            client.prenom = input("Nouveau prénom : ")
            print("Informations modifiées.")
            trouve = True
            break
    if not trouve:
        print("Aucun client trouvé avec ce numéro.")

else:
    print("Choix invalide.")

afficher_clients()