import gzip
import ssl
import urllib.request
from urllib.parse import urljoin


class DefaultHTTPClient:
    def __init__(self, proxies=None):
        self.proxies = proxies

    def download(self, uri, timeout=None, headers={}, verify_ssl=True):
        proxy_handler = urllib.request.ProxyHandler(self.proxies)
        https_handler = HTTPSHandler(verify_ssl=verify_ssl)
        opener = urllib.request.build_opener(proxy_handler, https_handler)
        opener.addheaders = headers.items()
        resource = opener.open(uri, timeout=timeout)
        base_uri = urljoin(resource.geturl(), ".")

        if resource.info().get("Content-Encoding") == "gzip":
            compressed_chunks = []
            total_compressed = 0
            suspicious_pattern_detected = False
            
            while True:
                chunk = resource.read(8192)
                if not chunk:
                    break
                compressed_chunks.append(chunk)
                total_compressed += len(chunk)
                if total_compressed % 8192 == 0:  
                    test_data = b''.join(compressed_chunks)
                    try:
                        partial_decompressed = gzip.decompress(test_data)
                        current_ratio = len(partial_decompressed) / total_compressed
                        if len(partial_decompressed) > total_compressed * 100: 
                            suspicious_pattern_detected = True
                        if len(partial_decompressed) > 100 * 1024 * 1024:  
                            raise ValueError(f"ZIP Bomb detected: decompressed data too large")
                            
                    except Exception as e:
                        pass
            
            compressed_data = b''.join(compressed_chunks)
            decompressed_data = gzip.decompress(compressed_data)
            final_ratio = len(decompressed_data) / len(compressed_data)
            if final_ratio > 500 or suspicious_pattern_detected:
                raise ValueError(f"ZIP Bomb detected: compression ratio {final_ratio:.0f}:1")
                
            content = decompressed_data.decode(
                resource.headers.get_content_charset(failobj="utf-8")
            )
        else:
            content = resource.read().decode(
                resource.headers.get_content_charset(failobj="utf-8")
            )
        return content, base_uri


class HTTPSHandler:
    def __new__(self, verify_ssl=True):
        context = ssl.create_default_context()
        if not verify_ssl:
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
        return urllib.request.HTTPSHandler(context=context)
