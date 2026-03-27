import grpc
import processor_pb2
import processor_pb2_grpc
import jwt
import datetime

SECRET_KEY = "tugas_rpc_rahasia"

def run():
    # 1. Generate Token (Simulasi Login) [cite: 10]
    token = jwt.encode({'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1)}, SECRET_KEY)
    metadata = [('authorization', token)]

    with grpc.insecure_channel('localhost:50051') as channel:
        stub = processor_pb2_grpc.ProcessorStub(channel)

        # Tes Fitur Counter [cite: 8]
        try:
            print("--- Menambah Counter ---")
            resp = stub.UpdateCounter(processor_pb2.CounterRequest(value=5), metadata=metadata)
            print(f"Counter sekarang: {resp.current_count}")
        except grpc.RpcError as e:
            print(f"Error: {e.details()}") [cite: 9]

        # Tes Fitur File Transfer (Ganti 'test.jpg' dengan file yang ada di folder Anda) [cite: 11]
        try:
            print("\n--- Mengirim Gambar ---")
            with open("test.jpg", "rb") as f:
                content = f.read()
            
            resp = stub.UploadMedia(processor_pb2.MediaRequest(
                file_name="test.jpg", 
                content=content
            ), metadata=metadata)
            
            print(f"Metadata Diterima: Nama={resp.name}, Size={resp.size_bytes} bytes, Type={resp.file_type}")
        except Exception as e:
            print(f"Gagal kirim file: {e}")

if __name__ == '__main__':
    run()