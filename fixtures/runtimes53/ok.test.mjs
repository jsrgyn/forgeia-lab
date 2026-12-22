import test from 'node:test'
import assert from 'node:assert/strict'
import {total} from './ok.mjs'
test('ignora nulos', () => assert.equal(total([1, null, 2]), 3))
