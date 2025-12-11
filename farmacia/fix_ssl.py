import ssl
import certifi

ssl._create_default_https_context = ssl._create_unverified_context

print("SSL fix applied — all certificates unverified (for Gmail use only)")
