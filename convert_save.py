#!/usr/bin/env python3
"""
Landstalker & Genesis SRAM Save Converter for Analogue Pocket
Supports bidirectional conversion between:
  - ericlewis / Standard Emulators (64KB / 8KB Packed 8-bit format)
  - Spiritualized Core (128KB 16-bit Word-Interleaved format: Even=0xFF, Odd=SRAM)
"""

import sys
import os

def decode_save_info(data_64k):
    """Decodes basic Landstalker save slot info from 64KB packed data."""
    if len(data_64k) < 0x418:
        return None
    magic = data_64k[0x08:0x12]
    if magic != b'KAN&MAKIKO':
        return None
    
    # Slot 0 data starts at 0x18
    slot0 = data_64k[0x18:0x18+1024]
    
    # Offsets inside slot 0:
    # 0xff0fe2 (hour): offset 285..286
    # 0xff0fe0 (min):  offset 283..284
    # 0xff120e (gold): offset 165..166
    # 0xff543e (curr hp): offset 169..170
    # 0xff547e (max hp):  offset 173..174
    # 0xff1206 (room id): offset 320..321
    
    hour = int.from_bytes(slot0[285:287], 'big')
    minute = int.from_bytes(slot0[283:285], 'big')
    gold = int.from_bytes(slot0[165:167], 'big')
    curr_hp = ((int.from_bytes(slot0[169:171], 'big') + 0x100) >> 8) & 0xff
    max_hp = ((int.from_bytes(slot0[173:175], 'big') + 0x100) >> 8) & 0xff
    room_id = int.from_bytes(slot0[320:322], 'big')
    
    # Checksum: sum of 1022 bytes
    csum = sum(slot0[:1023]) & 0xff
    stored_csum = slot0[1023]
    csum_ok = (csum == stored_csum)
    
    return {
        'magic': magic.decode('ascii', errors='replace'),
        'hour': hour,
        'minute': minute,
        'gold': gold,
        'curr_hp': curr_hp,
        'max_hp': max_hp,
        'room_id': room_id,
        'csum_ok': csum_ok
    }

def convert_packed_to_interleaved(data):
    """Converts 8-bit packed SRAM to 16-bit word-interleaved (128KB)."""
    # Pad to 64KB if smaller (e.g. 8KB)
    if len(data) < 65536:
        data = data + b'\xff' * (65536 - len(data))
    elif len(data) > 65536:
        data = data[:65536]
        
    interleaved = bytearray(131072)
    for i in range(65536):
        interleaved[i * 2] = 0xff
        interleaved[i * 2 + 1] = data[i]
    return bytes(interleaved)

def convert_interleaved_to_packed(data):
    """Converts 16-bit word-interleaved (128KB) to 8-bit packed (64KB)."""
    if len(data) < 131072:
        data = data + b'\xff' * (131072 - len(data))
    elif len(data) > 131072:
        data = data[:131072]
        
    packed = bytearray(65536)
    for i in range(65536):
        packed[i] = data[i * 2 + 1]
    return bytes(packed)

def main():
    if len(sys.argv) < 2:
        print("사용법 (Usage):")
        print("  python3 convert_save.py <입력_세이브파일> [출력_세이브파일]")
        print("")
        print("설명:")
        print("  - 입력 파일이 64KB(ericlewis)이면 -> 128KB(Spiritualized)로 자동 변환")
        print("  - 입력 파일이 128KB(Spiritualized)이면 -> 64KB(ericlewis)로 자동 변환")
        print("  - 출력 파일명을 생략하면 자동으로 적절한 이름으로 생성됩니다.")
        sys.exit(1)

    input_path = sys.argv[1]
    if not os.path.exists(input_path):
        print(f"오류: 입력 파일 '{input_path}'을(를) 찾을 수 없습니다.")
        sys.exit(1)

    with open(input_path, 'rb') as f:
        in_data = f.read()

    file_size = len(in_data)
    print(f"[*] 입력 파일: {input_path} (크기: {file_size:,} 바이트)")

    # Detection:
    # 128KB (131072 bytes) -> Interleaved
    # 64KB (65536 bytes) or 8KB (8192 bytes) -> Packed
    base, ext = os.path.splitext(input_path)

    if file_size == 131072:
        mode = 'to_packed'
        out_data = convert_interleaved_to_packed(in_data)
        default_out = f"{base}_ericlewis_64k{ext}"
        target_name = "ericlewis / 일반 에뮬레이터 (64KB 패킹)"
    else:
        mode = 'to_interleaved'
        out_data = convert_packed_to_interleaved(in_data)
        default_out = f"{base}_spiritualized_128k{ext}"
        target_name = "Spiritualized 코어 (128KB 인터리브)"

    output_path = sys.argv[2] if len(sys.argv) >= 3 else default_out

    # Analyze save data validity
    packed_for_analysis = out_data if mode == 'to_packed' else in_data
    info = decode_save_info(packed_for_analysis)

    if info:
        print(f"[+] 랜드스토커 세이브 무결성 검증 완료:")
        print(f"    - 매직 코드: {info['magic']} (정상)")
        print(f"    - 체크섬 검증: {'정상 일치 (Pass)' if info['csum_ok'] else '불일치 (Fail)'}")
        print(f"    - 플레이 시간: {info['hour']}시간 {info['minute']}분 ({info['hour']:02d}:{info['minute']:02d})")
        print(f"    - 보유 골드: {info['gold']:,} G")
        print(f"    - 체력(HP): {info['curr_hp']} / {info['max_hp']}")
        print(f"    - 저장 맵 ID: {info['room_id']}")
    else:
        print("[-] 랜드스토커 고유 헤더를 찾지 못했거나 일반 제네시스 세이브입니다. (변환은 계속 진행)")

    with open(output_path, 'wb') as f:
        f.write(out_data)

    print(f"[+] 변환 완료 -> {target_name}")
    print(f"[+] 저장 파일: {output_path} (크기: {len(out_data):,} 바이트)")

if __name__ == '__main__':
    main()
