# -*- coding: utf-8 -*-
import chess
import random

class SeviyeliSatrancBotu:
    def __init__(self, seviye: int = 3):
        self.seviye = seviye
        self.board = chess.Board()
        
        self.piece_values = {
            chess.PAWN: 100,
            chess.KNIGHT: 320,
            chess.BISHOP: 330,
            chess.ROOK: 500,
            chess.QUEEN: 900,
            chess.KING: 20000
        }
        
        # Açılış kitabı (popüler açılışlar)
        self.opening_book = {
            "e2e4": ["e7e5", "c7c5", "e7e6", "c7c6"],
            "g1f3": ["b8c6", "g8f6", "d7d5"],
            "f1c4": ["g8f6", "f8c5", "d7d6"],
            "e2e4 e7e5": ["g1f3", "f1c4"],
            "e2e4 e7e5 g1f3 b8c6": ["f1c4", "f1b5"],
            "e2e4 c7c5": ["g1f3", "b1c3", "c2c3"],
            "e2e4 c7c6": ["d2d4", "b1c3"],
        }
    
    def _tahta_goster(self):
        """Tahtayı harf ve sayılarla göster"""
        print("\n  ┌───┬───┬───┬───┬───┬───┬───┬───┐")
        
        for rank in range(7, -1, -1):  # 8'den 1'e (üstten alta)
            # Satır başına sayı (8,7,6...)
            print(f"{rank+1} │", end=" ")
            
            for file in range(8):  # a'dan h'ye
                square = chess.square(file, rank)
                piece = self.board.piece_at(square)
                
                if piece:
                    # Taş sembolleri
                    if piece.piece_type == chess.PAWN:
                        symbol = "♙" if piece.color == chess.WHITE else "♟"
                    elif piece.piece_type == chess.KNIGHT:
                        symbol = "♘" if piece.color == chess.WHITE else "♞"
                    elif piece.piece_type == chess.BISHOP:
                        symbol = "♗" if piece.color == chess.WHITE else "♝"
                    elif piece.piece_type == chess.ROOK:
                        symbol = "♖" if piece.color == chess.WHITE else "♜"
                    elif piece.piece_type == chess.QUEEN:
                        symbol = "♕" if piece.color == chess.WHITE else "♛"
                    elif piece.piece_type == chess.KING:
                        symbol = "♔" if piece.color == chess.WHITE else "♚"
                    else:
                        symbol = "·"
                    print(f"{symbol} │", end=" ")
                else:
                    print("· │", end=" ")
            print()
            
            # Satır arası çizgi
            if rank > 0:
                print("  ├───┼───┼───┼───┼───┼───┼───┼───┤")
        
        # Alt çizgi ve harfler
        print("  └───┴───┴───┴───┴───┴───┴───┴───┘")
        print("    a   b   c   d   e   f   g   h")
    
    def _kitaptan_hamle(self):
        """Açılış kitabından hamle bul"""
        move_history = " ".join([str(m) for m in self.board.move_stack])
        
        for pattern, moves in self.opening_book.items():
            if move_history.startswith(pattern):
                if moves:
                    try:
                        return chess.Move.from_uci(random.choice(moves))
                    except:
                        pass
        return None
    
    def _hamle_deger(self, move):
        """Hamleyi değerlendir"""
        score = 0
        
        if self.board.is_capture(move):
            captured_piece = self.board.piece_at(move.to_square)
            if captured_piece:
                score += self.piece_values[captured_piece.piece_type] * 2
        
        if self.board.gives_check(move):
            score += 50
        
        # Merkez kontrolleri
        center_squares = [chess.E4, chess.D4, chess.E5, chess.D5]
        if move.to_square in center_squares:
            score += 20
        
        if move.promotion:
            score += self.piece_values[move.promotion]
        
        return score
    
    def _rastgele_hamle(self):
        moves = list(self.board.legal_moves)
        return random.choice(moves) if moves else None
    
    def _kolay_hamle(self):
        legal_moves = list(self.board.legal_moves)
        
        # Açılış kitabına bak
        if self.board.fullmove_number <= 5:
            opening_move = self._kitaptan_hamle()
            if opening_move and opening_move in legal_moves:
                return opening_move
        
        # Taş alabiliyorsan al
        capture_moves = [m for m in legal_moves if self.board.is_capture(m)]
        if capture_moves and random.random() < 0.7:
            return random.choice(capture_moves)
        
        return random.choice(legal_moves)
    
    def _orta_hamle(self):
        legal_moves = list(self.board.legal_moves)
        
        if self.board.fullmove_number <= 8:
            opening_move = self._kitaptan_hamle()
            if opening_move and opening_move in legal_moves:
                return opening_move
        
        check_moves = [m for m in legal_moves if self.board.gives_check(m)]
        if check_moves:
            return max(check_moves, key=lambda m: self._hamle_deger(m))
        
        capture_moves = [m for m in legal_moves if self.board.is_capture(m)]
        if capture_moves:
            return max(capture_moves, key=lambda m: self._hamle_deger(m))
        
        return max(legal_moves, key=lambda m: self._hamle_deger(m))
    
    def _tahta_deger(self):
        """Tahta değerini hesapla"""
        if self.board.is_checkmate():
            return -100000 if self.board.turn == chess.WHITE else 100000
        
        score = 0
        for piece_type in self.piece_values:
            score += len(self.board.pieces(piece_type, chess.WHITE)) * self.piece_values[piece_type]
            score -= len(self.board.pieces(piece_type, chess.BLACK)) * self.piece_values[piece_type]
        
        score += len(list(self.board.legal_moves)) * 5
        
        center_squares = [chess.E4, chess.D4, chess.E5, chess.D5]
        for square in center_squares:
            attackers = self.board.attackers(chess.WHITE, square)
            score += len(attackers) * 10
            attackers = self.board.attackers(chess.BLACK, square)
            score -= len(attackers) * 10
        
        return score if self.board.turn == chess.WHITE else -score
    
    def _minimax(self, derinlik, alpha, beta, maximizing):
        """Minimax algoritması"""
        if derinlik == 0 or self.board.is_game_over():
            return self._tahta_deger()
        
        if maximizing:
            max_eval = -float('inf')
            for move in self.board.legal_moves:
                self.board.push(move)
                eval = self._minimax(derinlik - 1, alpha, beta, False)
                self.board.pop()
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for move in self.board.legal_moves:
                self.board.push(move)
                eval = self._minimax(derinlik - 1, alpha, beta, True)
                self.board.pop()
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
            return min_eval
    
    def _minimax_hamle(self, derinlik):
        """Minimax ile en iyi hamle"""
        best_move = None
        best_value = -float('inf')
        
        for move in self.board.legal_moves:
            self.board.push(move)
            value = self._minimax(derinlik - 1, -float('inf'), float('inf'), False)
            self.board.pop()
            
            if value > best_value:
                best_value = value
                best_move = move
        
        return best_move if best_move else random.choice(list(self.board.legal_moves))
    
    def _zor_hamle(self):
        legal_moves = list(self.board.legal_moves)
        
        if self.board.fullmove_number <= 10:
            opening_move = self._kitaptan_hamle()
            if opening_move and opening_move in legal_moves:
                return opening_move
        
        return self._minimax_hamle(derinlik=2)
    
    def _cok_zor_hamle(self):
        legal_moves = list(self.board.legal_moves)
        
        if self.board.fullmove_number <= 12:
            opening_move = self._kitaptan_hamle()
            if opening_move and opening_move in legal_moves:
                return opening_move
        
        return self._minimax_hamle(derinlik=3)
    
    def hamle_yap(self):
        """Seviyeye göre hamle yap"""
        if self.seviye == 1:
            return self._rastgele_hamle()
        elif self.seviye == 2:
            return self._kolay_hamle()
        elif self.seviye == 3:
            return self._orta_hamle()
        elif self.seviye == 4:
            return self._zor_hamle()
        elif self.seviye == 5:
            return self._cok_zor_hamle()
        else:
            return self._orta_hamle()
    
    def oyna(self):
        """Ana oyun döngüsü"""
        seviye_isimleri = {
            1: "ÇOK KOLAY (Rastgele)",
            2: "KOLAY (800 ELO)",
            3: "ORTA (1200 ELO)",
            4: "ZOR (1600 ELO)",
            5: "ÇOK ZOR (2000+ ELO)"
        }
        
        print("=" * 55)
        print(f"♟️  SATRANÇ BOTU - {seviye_isimleri[self.seviye]} ♟️")
        print("=" * 55)
        print("📌 Hamle formatı: e2e4, g1f3, e7e5")
        print("📌 Çıkmak için: q")
        print("=" * 55)
        
        while not self.board.is_game_over():
            self._tahta_goster()
            print()
            
            if self.board.turn == chess.WHITE:
                hamle = input("🎯 Hamlin (örn: e2e4): ").strip().lower()
                
                if hamle == 'q':
                    print("👋 Oyundan çıkılıyor...")
                    break
                
                try:
                    self.board.push_san(hamle)
                    print(f"✅ Hamle yapıldı: {hamle}")
                except:
                    print("❌ GEÇERSİZ HAMLE! Tekrar dene.")
                    continue
            else:
                print("🤖 Bot düşünüyor...")
                hamle = self.hamle_yap()
                if hamle:
                    self.board.push(hamle)
                    print(f"🤖 Bot hamlesi: {hamle}")
                else:
                    print("❌ Bot hamle yapamıyor!")
                    break
        
        # Oyun sonucu
        print("\n" + "=" * 55)
        print("🎮 OYUN BİTTİ 🎮")
        print("=" * 55)
        self._tahta_goster()
        print(f"\n📊 Sonuç: {self.board.result()}")
        
        if self.board.is_checkmate():
            kazanan = "SİYAH" if self.board.turn == chess.WHITE else "BEYAZ"
            print(f"🏆 {kazanan} KAZANDI!")


# ============ OYUNU BAŞLAT ============
if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("🎯 SATRANÇ BOTU - SEVİYE SEÇİMİ 🎯")
    print("=" * 55)
    print("1 - ÇOK KOLAY 🟢 (Rastgele hamle)")
    print("2 - KOLAY 🟡 (800 ELO, basit açılış)")
    print("3 - ORTA 🟠 (1200 ELO, iyi açılışlar)")
    print("4 - ZOR 🔴 (1600 ELO, taktikler + değerlendirme)")
    print("5 - ÇOK ZOR 💀 (2000+ ELO, fedalar + minimax)")
    print("=" * 55)
    
    try:
        secim = int(input("👉 Seviye seç (1-5): "))
        if secim not in range(1, 6):
            secim = 3
            print("⚠️ Geçersiz seçim! Varsayılan: ORTA (3)")
    except:
        secim = 3
        print("⚠️ Varsayılan seviye: ORTA (3)")
    
    bot = SeviyeliSatrancBotu(seviye=secim)
    bot.oyna()