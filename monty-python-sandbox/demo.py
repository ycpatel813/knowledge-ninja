"""Original Knowledge Ninja Monty demo. No model calls or host secrets."""
import importlib.metadata
from pathlib import Path
from tempfile import TemporaryDirectory
from pydantic_monty import Monty, MontyRuntimeError, MemoryFile, OSAccess


def shipping_fee(total: int) -> int:
    if not isinstance(total, int) or isinstance(total, bool) or not 0 <= total <= 100_000:
        raise ValueError('Invalid cart total')
    return 0 if total >= 500 else 49


def run():
    print('Monty version:', importlib.metadata.version('pydantic-monty'))
    with Monty() as pool:
        with pool.checkout() as session:
            total = session.feed_run('sum(prices)', inputs={'prices': [249, 399, 150]})
            print('1. Cart total:', total)
            assert total == 798
            session.feed_run('subtotal = 249 + 399 + 150')
            net = session.feed_run('subtotal - 50')
            print('2. Session subtotal minus coupon:', net)
            assert net == 748
            amount = session.feed_run('subtotal + shipping_fee(subtotal)', external_lookup={'shipping_fee': shipping_fee})
            print('3. Approved shipping tool, amount:', amount)
            assert amount == 798
        with pool.checkout() as session:
            try:
                session.feed_run('shipping_fee(798)')
                raise AssertionError('Unregistered host function ran')
            except MontyRuntimeError as e:
                assert type(e.exception()).__name__ == 'NameError'
                print('4. Unregistered host tool:', str(e).strip().splitlines()[-1])
        with pool.checkout() as session:
            env = OSAccess(files=[MemoryFile('/approved.txt', 'DEMO-APPROVED')])
            data = session.feed_run("from pathlib import Path\nPath('/approved.txt').read_text()", os=env)
            print('5. Explicit virtual file:', data)
            assert data == 'DEMO-APPROVED'
            with TemporaryDirectory() as tmp:
                host_file = Path(tmp) / 'demo.txt'
                host_file.write_text('FAKE-HOST-ONLY', encoding='utf-8')
                assert host_file.read_text() == 'FAKE-HOST-ONLY'
                print('6. Synthetic host file exists: True')
                try:
                    session.feed_run('Path(host_path).read_text()',
                                     inputs={'host_path': str(host_file)}, os=env)
                    raise AssertionError('Unexpected read')
                except MontyRuntimeError as e:
                    assert type(e.exception()).__name__ == 'FileNotFoundError'
                    print('   Sandbox read:', type(e.exception()).__name__)
                    print('   Host demo file not exposed: PASS')
        with pool.checkout(limits={'max_feed_duration_secs': 0.05}) as session:
            try:
                session.feed_run('sum(range(1000000000))')
                raise AssertionError('Expected timeout')
            except MontyRuntimeError as e:
                assert type(e.exception()).__name__ == 'TimeoutError'
                print('7. Resource limit:', str(e).strip().splitlines()[-1])
        with pool.checkout() as session:
            recovered = session.feed_run('2 + 3')
            print('8. Fresh session:', recovered)
            assert recovered == 5
    print('All demo assertions passed.')

if __name__ == '__main__':
    run()
