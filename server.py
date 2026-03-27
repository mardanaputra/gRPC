import grpc
from concurrent import futures
import processor_pb2
import processor_pb2_grpc
import threading
import jwt # Gunakan PyJWT
import datetime

SECRET_KEY = "tugas_rpc_rahasia"

class ProcessorServicer(processor_pb2_grpc.ProcessorServicer):
    def __init__(self):
        self.counter = 0
        self.lock = threading.Lock() # Untuk mencegah race condition [cite: 16]

    def validate_token(self, context):
        """Validasi Token JWT [cite: 10]"""
        metadata = dict(context.invocation_metadata())
        token = metadata.get('authorization')
        
        if not token:
            context.abort(grpc.StatusCode.UNAUTHENTICATED, "Token tidak ditemukan") [cite: 10]
        
        try:
            jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        except Exception:
            context.abort(grpc.StatusCode.UNAUTHENTICATED, "Token tidak valid atau expired") [cite: 10]

    def UpdateCounter(self, request, context):
        self.validate_token(context)
        
        # Error Handling: Validasi parameter [cite: 9]
        if request.value <= 0:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "Parameter salah: Nilai harus > 0") [cite: 9]

        with self.lock: # Real-time update tanpa race condition 
            self.counter += request.value
            current = self.counter
        
        return processor_pb2.CounterResponse(current_count=current)

    def UploadMedia(self, request, context):
        self.validate_token(context)
        
        # Ambil metadata dari file yang dikirim client [cite: 11]
        size = len(request.content)
        file_extension = request.file_name.split('.')[-1]
        
        return processor_pb2.MetadataResponse(
            name=request.file_name,
            size_bytes=size,
            file_type=file_extension
        )

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    processor_pb2_grpc.add_ProcessorServicer_to_server(ProcessorServicer(), server)
    server.add_insecure_port('[::]:50051')
    print("Server gRPC berjalan di port 50051...")
    server.start()
    server.wait_for_termination()

if __name__ == '__main__':
    serve()