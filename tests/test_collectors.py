from collectors.memory import collect_memory
from collectors.cpu import collect_cpu
from collectors.system import collect_system
from collectors.storage import collect_storage
from collectors.network import collect_network

def test_cpu_shape():
    data = collect_cpu()
    assert 0 <= data["percent"] <= 100
    assert isinstance(data["per_cpu_percent"], list)

def test_memory_shape():
    data = collect_memory()
    assert data["memory"]["total"] > 0
    assert 0 <= data["memory"]["percent"] <= 100

def test_system_shape():
    data = collect_system()
    assert data["os"]
    assert data["architecture"]

def test_storage_shape():
    data = collect_storage()
    assert "partitions" in data and "io" in data

def test_network_shape():
    data = collect_network()
    assert "interfaces" in data
    assert data["total_sent"] >= 0
