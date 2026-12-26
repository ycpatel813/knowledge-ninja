"""Pause at a host function call; local policy accepts or rejects the call."""
from pydantic_monty import Monty, MontyRuntimeError, FunctionSnapshot, MontyComplete
from demo import shipping_fee

with Monty() as pool:
    with pool.checkout() as session:
        snapshot = session.feed_start('shipping_fee(349)',
                                      external_lookup={'shipping_fee': shipping_fee})
        assert isinstance(snapshot, FunctionSnapshot)
        print('Paused at:', snapshot.function_name, snapshot.args)
        assert snapshot.function_name == 'shipping_fee'
        # This toy policy approves only the known function with safe numeric input.
        amount = shipping_fee(*snapshot.args)
        result = snapshot.resume({'return_value': amount})
        assert isinstance(result, MontyComplete)
        print('Policy approved:', result.output)
        assert result.output == 49
    with pool.checkout() as session:
        snapshot = session.feed_start('shipping_fee(349)',
                                      external_lookup={'shipping_fee': shipping_fee})
        assert isinstance(snapshot, FunctionSnapshot)
        try:
            snapshot.resume({'exception': PermissionError('Local policy declined')})
            raise AssertionError('Expected rejection')
        except MontyRuntimeError as exc:
            assert type(exc.exception()).__name__ == 'PermissionError'
            print('Policy declined:', str(exc).splitlines()[-1])
print('Both policy cases passed.')
