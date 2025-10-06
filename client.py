import hashlib
from multichain import MultiChainClient
import json
rpcuser = "multichainrpc"
rpcpassword = "BZxVswyjHY6gZf8RrDPNmdcPAmbdZ37gEADXmoE4XemW"
rpchost = "127.0.0.1"
# rpchost = "10.0.3.188"
rpcport = "4340"
chainname = "chain4"
mc =MultiChainClient(rpchost, rpcport, rpcuser, rpcpassword)
server_address = mc.getaddresses()[0]
print(mc)
print(server_address)