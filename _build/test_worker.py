# -*- coding: utf-8 -*-
"""worker.js 검증 — 문법(esprima) + 동작(quickjs).

동작 검증은 Cloudflare 의 fetch 핸들러를 그대로 돌린다(Response/Headers/URL/Request 는
_build/worker_test.js 안에서 얇게 흉내 낸다). 실제 KV 대신 Map 을 쓰므로
"로직이 맞는가"를 보는 테스트이고, 배포 후에는 실제 주소로 한 번 더 확인해야 한다.

    python3 _build/test_worker.py

quickjs/esprima 가 없으면 문법 검사만 하거나 건너뛴다(설치: pip install quickjs esprima).
"""
import os
import sys
import json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WORKER = os.path.join(ROOT, "worker.js")
TESTJS = os.path.join(HERE, "worker_test.js")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def syntax_check(src):
    try:
        import esprima
    except ImportError:
        print("SKIP 문법 검사 (esprima 없음)")
        return True
    try:
        esprima.parseModule(src)
        print("PASS worker.js 문법 (ES module)")
        return True
    except Exception as e:
        print("FAIL worker.js 문법:", e)
        return False


def behavior_check(src):
    try:
        import quickjs
    except ImportError:
        print("SKIP 동작 검증 (quickjs 없음 — pip install quickjs)")
        return True

    ctx = quickjs.Context()
    ctx.set_time_limit(30)
    # export default → 전역 변수로 옮겨 같은 컨텍스트에서 돌린다
    if "export default" not in src:
        print("FAIL worker.js 에 export default 가 없음")
        return False
    injected = src.replace("export default", "globalThis.__worker__ =", 1)

    try:
        ctx.eval(injected)
    except Exception as e:
        print("FAIL worker.js 로드:", e)
        return False

    try:
        ctx.eval(read(TESTJS))
    except Exception as e:
        print("FAIL 테스트 스크립트 로드:", e)
        return False

    for _ in range(100000):
        try:
            pending = ctx.execute_pending_job()
        except Exception as e:
            print("FAIL 실행 중 예외:", e)
            return False
        if not pending:
            break

    try:
        out = json.loads(ctx.eval("JSON.stringify(globalThis.__out__)"))
    except Exception as e:
        print("FAIL 결과 읽기:", e)
        return False

    for line in out["lines"]:
        print(line)
    print("\n동작 검증: PASS %d / FAIL %d" % (out["pass"], out["fail"]))
    return out["fail"] == 0


def main():
    src = read(WORKER)
    ok = syntax_check(src)
    ok = behavior_check(src) and ok
    print("\nRESULT:", "OK" if ok else "HAS FAILURES")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
