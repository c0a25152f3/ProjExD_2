import os
import random
import sys
import time
import pygame as pg#改行を消しました。


WIDTH, HEIGHT = 1100, 650
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 押下キーと移動量の対応辞書
DELTA = {
    pg.K_UP:    [0, -5],
    pg.K_DOWN:  [0, +5],
    pg.K_LEFT:  [-5, 0],
    pg.K_RIGHT: [+5, 0],
}


def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """
    Rectオブジェクトが画面内かどうか判定する
    引数：こうかとんRectまたは爆弾Rect
    戻り値：横方向・縦方向の真理値タプル（True: 画面内 / False: 画面外）
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    """
    ゲームオーバー画面を5秒間表示する
    引数：screenサーフェス
    """
    # 半透明の黒いオーバーレイを作成
    over_img = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(over_img, (0, 0, 0), (0, 0, WIDTH, HEIGHT))
    over_img.set_alpha(128)

    # 「GameOver」テキストを中央に描画
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("GameOver", True, (255, 255, 255))
    txt_rct = txt.get_rect()
    txt_rct.center = WIDTH//2, HEIGHT//2
    over_img.blit(txt, txt_rct)

    # 泣いているこうかとんをテキストの左右に描画
    cryingkk_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    cryingkk_rct = cryingkk_img.get_rect()
    cryingkk_rct.centery = HEIGHT//2
    cryingkk_rct.centerx = WIDTH//2 - 200
    over_img.blit(cryingkk_img, cryingkk_rct)
    cryingkk_rct.centerx = WIDTH//2 + 200
    over_img.blit(cryingkk_img, cryingkk_rct)

    # 画面に表示して5秒待機
    screen.blit(over_img, [0, 0])
    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    爆弾画像リストと加速度リストを生成する
    戻り値：爆弾Surfaceリスト・加速度リスト
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")

    # こうかとんの初期設定
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    # 爆弾の初期設定
    bb_imgs, bb_accs = init_bb_imgs()
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()
    bb_rct.centerx = random.randint(0, WIDTH)
    bb_rct.centery = random.randint(0, HEIGHT)
    vx, vy = +5, +5  # 爆弾の速度

    clock = pg.time.Clock()
    tmr = 0

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return

        screen.blit(bg_img, [0, 0])

        # こうかとんの移動
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        kk_rct.move_ip(sum_mv)
        # 画面外に出たら元の位置に戻す
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])

        # 爆弾の拡大・加速
        idx = min(tmr//500, 9)
        avx = vx * bb_accs[idx]
        avy = vy * bb_accs[idx]
        bb_img = bb_imgs[idx]
        cx, cy = bb_rct.center
        bb_rct.width = bb_img.get_width()
        bb_rct.height = bb_img.get_height()
        bb_rct.center = (cx, cy)
        bb_rct.move_ip(avx, avy)

        # 画面外に出たら速度の符号を反転して跳ね返す
        yoko, tate = check_bound(bb_rct)
        if not yoko:
            vx *= -1
        if not tate:
            vy *= -1

        # 衝突判定：こうかとんと爆弾が重なったらゲームオーバー
        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return

        screen.blit(kk_img, kk_rct)
        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()