
# Publication
g = 5       # base number
n = 23      # modulo

# Alice and Bob select private number
alice_private = 6  # Alice private number
bob_private = 15   # Bob private number

# Alice and Bob generate public value to exchange
alice_public = pow(g, alice_private, n)  # g^a mod n
bob_public = pow(g, bob_private, n)      # g^b mod n

# Hacker see all public information
hacker_sees = {
    'g': g,
    'n': n,
    'alice_public': alice_public,
    'bob_public': bob_public
}

# Alice and Bob calculate the common key
alice_shared = pow(bob_public, alice_private, n)  # (g^b)^a mod n
bob_shared = pow(alice_public, bob_private, n)    # (g^a)^b mod n

# Hacker tries to generate the commonkey by random number
hacker_private = 13  # random private number
hacker_fake_key = pow(alice_public, hacker_private, n)

# Result
print("Common key calculated by Alice:", alice_shared)
print("Common key calculated by Bob:  ", bob_shared)
print("Common key calculated by Hacker:  ", hacker_fake_key)
print("Hacker see:", hacker_sees)
