from __future__ import print_function

import copy
import math
import os
import sys
import unittest

try:
    from StringIO import StringIO   # Python 2.x
except ImportError:
    from io import StringIO         # Python 3.x

try:
    from collections import OrderedDict     # Python 3.x
except ImportError:
    from ordereddict import OrderedDict     # Python 2.x

try:
    import numpy
    has_numpy = True
except ImportError:
    has_numpy = False

try:
    import yaml
    has_yaml = True
except ImportError:
    has_yaml = False

# Include parent path in case we are running within the tests directory
sys.path.insert(1, '../')
import f90nml
import f90nml.cli
from f90nml.fpy import pybool, pycomplex, pyfloat
from f90nml.findex import FIndex


class Test(unittest.TestCase):

    def setUp(self):
        # Move to test directory if running from setup.py
        if os.path.basename(os.getcwd()) != 'tests':
            os.chdir('tests')

        # Construct the reference namelist values

        self.empty_file = {}

        self.empty_nml = {'empty_nml': {}}

        self.null_nml = {
            'null_nml': {'null_value': None},
            'null_comma_nml': {'null_comma': None},
            'null_nocomma_rpt_nml': {
                'null_one': None,
                'null_two': None,
            }
        }

        self.unset_nml = {
            'unset_nml': {
                'x': None,
                'y': None
            }
        }

        self.types_nml = {
            'types_nml': {
                'v_integer': 1,
                'v_float': 1.0,
                'v_complex': 1+2j,
                'v_logical': True,
                'v_string': 'Hello',
            }
        }

        self.vector_nml = {
            'vector_nml': {
                'v': [1, 2, 3, 4, 5],
                'v_idx': [1, 2, 3, 4],
                'v_idx_ooo': [1, 2, 3, 4],
                'v_range': [1, 2, 3, 4],
                'v_start_zero': [1, 2, 3, 4],
                'v_start_minusone': [1, 2, 3, 4, 5],
                'v_zero_adj': [1, None, 3, 4],
                'v_zero_adj_ooo': [1, None, 3, 4],
                'v_implicit_start': [1, 2, 3, 4],
                'v_implicit_end': [1, 2, 3, 4],
                'v_implicit_all': [1, 2, 3, 4],
                'v_null_start': [None, 2, 3, 4],
                'v_null_interior': [1, 2, None, 4],
                'v_null_end': [1, 2, 3, None],
                'v_zero': [1, 0, 3],
                'v_stride': [1, None, 3, None, 5, None, 7],
                'v_single': [1],
                'v_implicit_merge': [1, 2],
                'v_explicit_merge': [1, 2],
                'v_complex': [1+2j, 3+4j, 5+6j],
            }
        }

        self.str_array_nml = {
            'str_array_nml': {
                'names': [
                    'abcdefg',
                    'tuvwxyz',
                    'abc123',
                    '123abc',
                    'abcdefg',
                    'abcdefghijklmnopqrstuvwxyz',
                    'xyz321',
                ],
            }
        }

        self.multidim_nml = {
            'multidim_nml': {
                'v2d': [[1, 2], [3, 4]],
                'v3d': [[[1, 2], [3, 4]], [[5, 6], [7, 8]]],
                'w3d': [[[1, 2, 3, 4],
                         [5, 6, 7, 8],
                         [9, 10, 11, 12]],
                        [[13, 14, 15, 16],
                         [17, 18, 19, 20],
                         [21, 22, 23, 24]]],
                'v2d_explicit': [[1, 2], [3, 4]],
                'v2d_outer': [[1], [2], [3], [4]],
                'v2d_inner': [[1, 2, 3, 4]],
                'v2d_sparse': [[1, 2], [None, None], [5, 6]]
            }
        }

        self.multidim_neg_index_nml = {
            'multidim_neg_index_nml': {
                'a': [[0, 4, 8], [1, 5, 9], [2, 6, 10], [3, 7, 11]]
            }
        }

        self.multidim_ooo_nml = {
            'multidim_ooo_nml': {
                'a': [[1], [None, 2]],
                'b': [[1], [None, None, 3]],
            }
        }

        self.md_rowmaj_nml = {
            'multidim_nml': {
                'v2d': [[1, 3], [2, 4]],
                'v3d': [[[1, 5], [3, 7]], [[2, 6], [4, 8]]],
                'w3d': [[[1, 13], [5, 17], [9, 21]],
                        [[2, 14], [6, 18], [10, 22]],
                        [[3, 15], [7, 19], [11, 23]],
                        [[4, 16], [8, 20], [12, 24]]],
                'v2d_explicit': [[1, 3], [2, 4]],
                'v2d_outer': [[1, 2, 3, 4]],
                'v2d_inner': [[1], [2], [3], [4]],
                'v2d_sparse': [[1, None, 5], [2, None, 6]]
            }
        }

        self.dense_array_nml = {
            'sparse_array_nml': {
                'x': [
                    [1, None, None],
                    [None, None, None],
                    [None, None, 2],
                ]
            }
        }

        self.sparse_array_nml = {
            'sparse_array_nml': {
                'x': [
                    [1],
                    [],
                    [None, None, 2],
                ]
            }
        }

        self.default_one_index_nml = {
            'default_index_nml': {
                'v': [1, 2, 3, 4, 5]
            }
        }

        self.default_zero_index_nml = {
            'default_index_nml': {
                'v': [1, 2, None, 3, 4, 5]
            }
        }

        self.global_index_nml = {
            'global_index_nml': {
                'v_zero': [1, 2, 3, 4],
                'v_neg': [1, 2, 3, 4],
                'v_pos': [None, 1, 2, 3, 4]
            }
        }

        self.float_nml = {
            'float_nml': {
                'v_float': 1.,
                'v_decimal_start': .1,
                'v_decimal_end': 1.,
                'v_negative': -1.,
                'v_single': 1.,
                'v_double': 1.,
                'v_single_upper': 1.,
                'v_double_upper': 1.,
                'v_positive_index': 10.,
                'v_negative_index': 0.1,
                'v_no_exp_pos': 1.,
                'v_no_exp_neg': 1.,
                'v_no_exp_pos_dot': 1.,
                'v_no_exp_neg_dot': 1.,
                'v_neg_no_exp_pos': -1.,
                'v_neg_no_exp_neg': -1.,
                'v_pos_decimal': 0.01,
                'v_neg_decimal': -0.01,
            }
        }

        self.string_nml = {
            'string_nml': {
                'str_basic': 'hello',
                'str_no_delim': 'hello',
                'str_no_delim_token': '+hello',
                'str_no_delim_no_esc': "a''b",
                'single_esc_delim': "a 'single' delimiter",
                'double_esc_delim': 'a "double" delimiter',
                'double_nested': "''x'' \"y\"",
                'str_list': ['a', 'b', 'c'],
                'slist_no_space': ['a', 'b', 'c'],
                'slist_no_quote': ['a', 'b', 'c'],
                'slash': 'back\\slash',
            }
        }

        self.string_multiline_nml = {
            'string_multiline_nml': {
                'empty': '',
                'trailing_whitespace': '  '
            }
        }

        self.dtype_nml = {
            'dtype_nml': {
                'dt_scalar': {'val': 1},
                'dt_stack': {'outer': {'inner': 2}},
                'dt_vector': {'vec': [1, 2, 3]}
            },
            'dtype_multi_nml': {
                'dt': {
                    'x': 1,
                    'y': 2,
                    'z': 3,
                }
            },
            'dtype_nested_nml': {
                'f': {
                    'g': {
                        'x': 1,
                        'y': 2,
                        'z': 3,
                    }
                }
            },
            'dtype_field_idx_nml': {
                'f': {
                    'x': [1, 2, 3]}
                },
            'dtype_vec_nml': {
                'a': {
                    'b': [
                        {'c': 1, 'd': 2},
                        {'c': 3, 'd': 4},
                        {'c': 5, 'd': 6}
                    ]
                }
            },
            'dtype_sparse_vec_nml': {
                'a': {
                    'b': [{'c': 2}]     # NOTE: start_index is 2
                }
            },
            'dtype_single_value_vec_nml': {
                'a': [{'b': 1}]
            },
            'dtype_single_vec_merge_nml': {
                'a': {
                    'b': [{'c': 1, 'd': 2}]
                }
            },
            'dtype_list_ooo_noidx': {
                'a': [
                    {'i': 123},
                    {'i': 456},
                    {'i': 789},
                ],
            },
            'dtype_vec_range_nml': {
                'arr': [
                    {'foo': 1.0, 'bar': 3.0},
                    {'foo': 2.0, 'bar': 4.0},
                ],
            },
            'dtype_vec_open_range_nml': {
                'var': [
                    {'ele_name': 'P1_PIP5'},
                    {'ele_name': 'M2_PIP0'},
                ],
            },
            'dtype_vec_open_range_single_nml': {
                'var': [
                    {'ele_name': 'O_L1'},
                ],
            },
            'dtype_vec_range_then_single_nml': {
                'var': [
                    {'ele_name': 'a', 'attribute': 'p', 'low_lim': 0.001},
                    {'ele_name': 'b', 'attribute': 'q'},
                    {'ele_name': 'c', 'attribute': 'r', 'low_lim': 0.001},
                    {'ele_name': 'd', 'attribute': 's'},
                    {'ele_name': 'e', 'attribute': 't'},
                    {'ele_name': 'f', 'attribute': 'u'},
                ],
            },
            'dtype_positional_nml': {
                'datum': [
                    ['beta.a', '', '', 'M1', 'target', 4.5, 10.0],
                    ['alpha.a', '', '', 'M1', 'target', 6.7, 100.0],
                ],
            },
            'dtype_positional_mixed_nml': {
                'datum': [
                    ['eta.x', '', 'M1', 'target', 1.2, 100.0],
                    {
                        'data_type': 'expression: a - b',
                        'meas': 0.0,
                        'weight': 1.0,
                    },
                    {
                        'data_type': 'expression: c - d',
                        'meas': 0.0,
                        'weight': 1.0,
                    },
                ],
            },
            'dtype_positional_then_field_nml': {
                'design_lattice': [
                    {
                        '_positional_row': ['bmad.lat'],
                        'dynamic_aperture_calc': True,
                    },
                ],
            },
            'dtype_unindexed_positional_then_field_nml': {
                'f': {
                    '_positional_row': ['hello'],
                    'x': 42,
                },
            },
            'dtype_scatter_over_dt_array_nml': {
                'var': [
                    {'ele_name': 'a', 'attribute': 'k1'},
                    {'ele_name': 'b', 'attribute': 'k2'},
                    {'ele_name': 'c', 'attribute': 'k3'},
                ],
            },
            'dtype_nested_parent_idx_nml': {
                'arr': [
                    {'inner': {'foo': 1.0}},
                    {'inner': {'foo': 2.0}},
                ],
            },
            'dtype_nested_parent_idx_multi_nml': {
                'arr': [
                    {'inner': {'foo': 1.0, 'bar': 3.0}},
                    {'inner': {'foo': 2.0, 'bar': 4.0}},
                ],
            },
            'dtype_triple_nested_parent_idx_nml': {
                'arr': [
                    {'a': {'b': {'c': 1.0}}},
                    {'a': {'b': {'c': 2.0}}},
                ],
            },
            'dtype_mixed_flat_then_nested_nml': {
                'arr': [
                    {'foo': 1.0, 'inner': {'bar': 3.0}},
                    {'foo': 2.0, 'inner': {'bar': 4.0}},
                ],
            },
            'dtype_strided_parent_idx_nml': {
                'arr': [
                    {'foo': 10.0},
                    None,
                    {'foo': 30.0},
                    None,
                    {'foo': 50.0},
                ],
            },
            'dtype_scatter_partial_nml': {
                'var': [
                    {'x': 1},
                    {'attr': 'a'},
                    {'attr': 'b'},
                ],
            },
            'dtype_scatter_irregular_nml': {
                'var': [
                    {'attr': 'a'},
                    {'x': 2},
                    {'attr': 'c'},
                    {'attr': 'd'},
                ],
            },
            'dtype_scatter_nested_nml': {
                'var': [
                    {'x': 1, 'inner': {'foo': 1.0}},
                    {'x': 2, 'inner': {'foo': 2.0}},
                ],
            },
            'dtype_open_start_parent_idx_nml': {
                'arr': [
                    {'inner': {'foo': 1.0}},
                    {'inner': {'foo': 2.0}},
                ],
            },
            'dtype_positional_gap_nml': {
                'datum': [['a', 1], None, ['b', 2]],
            },
            'config_issue_185': {
                'settings': [
                    {'flag': True},
                    {'flag': False},
                ]
            },
            'config_issue_185_unsectioned': {
                'settings': {'flag': [True, False]},
            },
        }

        self.dtype_case_nml = {
            'dtype_mixed': {
                'b': {
                    'c_d_e': [{'id': 1}, {'id': 2}]
                }
            },
            'dtype_list_in_list': {
                'b': {
                    'c': [
                        {'id': 1},
                        {'id': 2},
                        {'id': 3},
                        {'id': 4, 'd': {'e': [10, 11]}}
                    ]
                }
            },
            'dtype_upper_scalar': {
                'b': {
                    'c': 1,
                    'd': [{'id': 2}],
                }
            },
            'dtype_upper_list': {
                'b': {
                    'c': [{'id': 1}, {'id': 2}]
                }
            },
            'dtype_index_overwrite': {
                'b': {
                    'c': [{'d': 1, 'e': 2, 'f': 3, 'g': 4, 'h': 5}]
                }
            },
            'dtype_list_staggered': {
                'b': {
                    'c': [
                        {'a': 1}, None, None, {'a': 1},
                        None, None, None, {'a': 1}
                    ]
                }
            },
        }

        self.bcast_nml = {
            'bcast_nml': {
                'x': [2.0, 2.0],
                'y': [None, None, None],
                'z': [True, True, True, True],
            },
            'bcast_nml_comma': {
                'x': [2.0, 2.0],
                'y': [None, None, None],
                'z': [True, True, True, True],
            },
            'bcast_endnull_nml': {
                'x': [2.0, 2.0],
                'y': [None, None, None],
            },
            'bcast_endnull_nml_comma': {
                'x': [2.0, 2.0],
                'y': [None, None, None],
            },
            'bcast_mixed_nml': {
                'x': [1, 1, 1, 2, 3, 4],
                'y': [1, 1, 1, 2, 2, 3],
            },
            'bcast_mixed_null_nml': {
                'x': [1, None, None, None, 3, 4],
                'y': [1, 1, 1, None, None, None, 3, 4],
                'z': [1, None, None, None, None, 4],
            },
        }

        self.comment_nml = {
            'comment_nml': {
                'v_cmt_inline': 123,
                'v_cmt_in_str': 'This token ! is not a comment',
                'v_cmt_after_str': 'This ! is not a comment',
            }
        }

        self.comment_alt_nml = {
            'comment_alt_nml': {
                'x': 1,
                'z': 3}
        }

        # NOTE: Methods for setting up namelists with repeated groups is still
        #   a work in progress.  This is a temporary solution to get past the
        #   issue and focus on other related matters.

        # Old repeat group method
        #
        # self.cogroup_nml = {
        #     'cogroup_nml': [{'x': 1}, {'x': 2}],
        #     'case_check_nml': [{'y': 1}, {'y': 2}],
        # }

        # Possibly temporary construction of repeated group
        self.cogroup_nml = f90nml.Namelist()
        self.cogroup_nml['cogroup_nml'] = {'x': 1}
        self.cogroup_nml.add_cogroup('cogroup_nml', {'x': 2})
        self.cogroup_nml['case_check_nml'] = {'y': 1}
        self.cogroup_nml.add_cogroup('case_check_nml', {'y': 2})

        self.cogroup_ord_nml = f90nml.Namelist()
        self.cogroup_ord_nml['cogroup_nml'] = {'x': 1}
        self.cogroup_ord_nml['case_check_nml'] = {'y': 1}
        self.cogroup_ord_nml.add_cogroup('cogroup_nml', {'x': 2})
        self.cogroup_ord_nml.add_cogroup('case_check_nml', {'y': 2})

        self.cogroup_set_nml = f90nml.Namelist()
        self.cogroup_set_nml['cogroup_nml'] = {'z': 3}
        self.cogroup_set_nml.add_cogroup('cogroup_nml', {'x': 2})
        self.cogroup_set_nml['case_check_nml'] = {'y': 1}
        self.cogroup_set_nml.add_cogroup('case_check_nml', {'y': 2})

        self.cogroup_del_nml = f90nml.Namelist()
        self.cogroup_del_nml['case_check_nml'] = {'y': 1}
        self.cogroup_del_nml.add_cogroup('case_check_nml', {'y': 2})

        self.key_repeat_nml = {
            'key_repeat_nml': {'a': 3}
        }

        self.f77_nml = {
            'f77_nml_dollar': {'x': 123},
            'f77_nml': {'x': 123},
            'next_f77_nml': {'y': 'abc'},
            'another_f77_nml': {'z': 99},
        }

        self.dollar_nml = {'dollar_nml': {'v': 1.}}

        self.multiline_nml = {
            'multiline_nml': {
                'x': [
                    1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
                    1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
                    1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
                    1, 1, 1, 1, 1, 1, 1, 1
                ]
            }
        }

        self.long_string_nml = {
            'long_string_nml': {
                's': ' '.join(12 * ['abcdefghijklmnopqrstuvwxyz'])
            }
        }

        self.ext_token_nml = {'ext_token_nml': {'x': 1}}

        self.list_patch_nml = {
            'list_patch_nml': {
                'x': ['1', '2', '3', '4', '5']
            }
        }

        self.repatch_nml = {
            'repatch_nml': {
                'x': [5, 6],
                'y': {'z': 7}
            },
            'newgrp_nml': {
                'a': 1,
                'b': 2,
            }
        }

        self.winfmt_nml = {'blah': {'blah': 1}}

        self.extern_cmt_nml = {
            'efitin': {
                'abc': 0,
            }
        }

        self.ieee_nml = {
            'ieee_nml': {
                'base_inf': float('inf'),
                'neg_inf': float('-inf'),
                'plus_inf': float('inf'),
                'base_nan': float('nan'),
                'plus_nan': float('nan'),
                'neg_nan': float('nan'),
            }
        }

        if has_numpy:
            self.numpy_nml = {
                'numpy_nml': OrderedDict((
                        ('np_integer', numpy.int64(1)),
                        ('np_float', numpy.float64(1.0)),
                        ('np_complex', numpy.complex128(1+2j)),
                    )
                )
            }
            self.numpy_0d_nml = {
                'numpy_0d_nml': OrderedDict((
                        ('np_0d_integer', numpy.array(1)),
                        ('np_0d_float', numpy.array(1.0)),
                        ('np_0d_complex', numpy.array(1+2j)),
                        ('np_0d_logical', numpy.array(True)),
                        ('np_0d_string', numpy.array("abc")),
                    )
                )
            }
            arr_2d = numpy.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
            arr_3d = numpy.array([[[1, 2], [3, 4]], [[5, 6], [7, 8]]])
            self.numpy_nd_nml = {
                'numpy_nd_nml': OrderedDict((
                        ('np_1d_integer', numpy.array([1, 2, 3])),
                        ('np_1d_float', numpy.array([4.0, 5.0, 6.0])),
                        ('np_1d_complex', numpy.array([7 + 1j, 8 + 1j, 9 + 1j])),
                        ('np_2d_integer', numpy.array([[1, 2, 3], [4, 5, 6]])),
                        ('np_2d_float', arr_2d),
                        ('np_3d_integer', arr_3d),
                    )
                )
            }

        if os.path.isfile('tmp.nml'):
            os.remove('tmp.nml')

    # Support functions
    def assert_file_equal(self, source_fname, target_fname):
        with open(source_fname) as source:
            with open(target_fname) as target:
                source_str = source.read()
                target_str = target.read()
                self.assertEqual(source_str, target_str)

    def assert_write(self, nml, target_fname, sort=False):
        self.assert_write_path(nml, target_fname, sort)
        self.assert_write_file(nml, target_fname, sort)

    def assert_write_path(self, nml, target_fname, sort=False):
        tmp_fname = 'tmp.nml'
        f90nml.write(nml, tmp_fname, sort=sort)
        try:
            self.assert_file_equal(tmp_fname, target_fname)
        finally:
            os.remove(tmp_fname)

    def assert_write_file(self, nml, target_fname, sort=False):
        tmp_fname = 'tmp.nml'
        with open(tmp_fname, 'w') as tmp_file:
            f90nml.write(nml, tmp_file, sort=sort)
            self.assertFalse(tmp_file.closed)
        try:
            self.assert_file_equal(tmp_fname, target_fname)
        finally:
            os.remove(tmp_fname)

    def get_cli_output(self, args, get_stderr=False):
        argv_in, stdout_in, stderr_in = sys.argv, sys.stdout, sys.stderr

        sys.argv = args
        sys.stdout = StringIO()
        sys.stderr = StringIO()

        try:
            f90nml.cli.parse()
        except SystemExit:
            pass

        sys.stdout.seek(0)
        stdout = sys.stdout.read()
        sys.stdout.close()

        sys.stderr.seek(0)
        stderr = sys.stderr.read()
        sys.stderr.close()

        sys.argv, sys.stdout, sys.stderr = argv_in, stdout_in, stderr_in

        # TODO: Some way to check both would be more useful...
        if get_stderr:
            return stderr
        else:
            return stdout

    # Tests
    def test_empty_file(self):
        test_nml = f90nml.read('empty_file')
        self.assertEqual(self.empty_file, test_nml)

    def test_empty_nml(self):
        test_nml = f90nml.read('empty.nml')
        self.assertEqual(self.empty_nml, test_nml)
        self.assert_write(test_nml, 'empty.nml')

    def test_null(self):
        test_nml = f90nml.read('null.nml')
        self.assertEqual(self.null_nml, test_nml)
        self.assert_write(test_nml, 'null_target.nml')

    def test_null_end_comma(self):
        test_nml = f90nml.read('null.nml')
        test_nml.end_comma = True
        self.assertEqual(self.null_nml, test_nml)
        self.assert_write(test_nml, 'null_target_end_comma.nml')

    def test_unset(self):
        test_nml = f90nml.read('unset.nml')
        self.assertEqual(self.unset_nml, test_nml)
        self.assert_write(test_nml, 'unset.nml')

    def test_types(self):
        test_nml = f90nml.read('types.nml')
        self.assertEqual(self.types_nml, test_nml)
        self.assert_write(test_nml, 'types.nml')

    def test_vector(self):
        test_nml = f90nml.read('vector.nml')
        self.assertEqual(self.vector_nml, test_nml)
        self.assert_write(test_nml, 'vector_target.nml')

    def test_vector_default_index(self):
        test_nml = f90nml.read('vector.nml')
        test_nml.default_start_index = 2
        self.assertEqual(self.vector_nml, test_nml)
        self.assert_write(test_nml, 'vector_default_idx.nml')

    def test_string_array(self):
        test_nml = f90nml.read('string_array.nml')
        test_nml.split_strings = True
        self.assertEqual(self.str_array_nml, test_nml)
        self.assert_write(test_nml, 'string_array_target.nml')

    def test_multidim(self):
        test_nml = f90nml.read('multidim.nml')
        self.assertEqual(self.multidim_nml, test_nml)
        self.assert_write(test_nml, 'multidim_target.nml')

    def test_multidim_neg_index(self):
        test_nml = f90nml.read('multidim_neg_index.nml')
        self.assertEqual(self.multidim_neg_index_nml, test_nml)
        self.assert_write(test_nml, 'multidim_neg_index_target.nml')

    def test_multidim_ooo(self):
        test_nml = f90nml.read('multidim_ooo.nml')
        self.assertEqual(self.multidim_ooo_nml, test_nml)
        self.assert_write(test_nml, 'multidim_ooo_target.nml')

    def test_numpy_multidim(self):
        if not has_numpy:
            return
        test_nml = f90nml.read('numpy_nd.nml')
        self.assertEqual(f90nml.Namelist(self.numpy_nd_nml), test_nml)

    def test_rowmaj_multidim(self):
        parser = f90nml.Parser()
        parser.row_major = True
        test_nml = parser.read('multidim.nml')
        self.assertEqual(self.md_rowmaj_nml, test_nml)

    def test_dense_arrays(self):
        parser = f90nml.Parser()
        test_nml = parser.read('sparse_array.nml')
        self.assertEqual(self.dense_array_nml, test_nml)

    def test_sparse_arrays(self):
        parser = f90nml.Parser()
        parser.sparse_arrays = True
        test_nml = parser.read('sparse_array.nml')
        self.assertEqual(self.sparse_array_nml, test_nml)

    def test_vector_too_long(self):
        sys_stderr = sys.stderr
        sys.stderr = StringIO()
        test_nml = f90nml.read('values_exceed_index.nml')
        # TODO: Check values
        sys.stderr = sys_stderr

    def test_parser_property_invalid(self):
        parser = f90nml.Parser()
        self.assertRaises(TypeError, setattr, parser, 'comment_tokens', 123)
        self.assertRaises(TypeError, setattr, parser,
                          'default_start_index', 'abc')
        self.assertRaises(TypeError, setattr, parser, 'sparse_arrays', 'abc')
        self.assertRaises(TypeError, setattr, parser,
                          'global_start_index', 'abc')
        self.assertRaises(TypeError, setattr, parser, 'row_major', 'abc')
        self.assertRaises(TypeError, setattr, parser, 'strict_logical', 'abc')

    def test_float(self):
        test_nml = f90nml.read('float.nml')
        self.assertEqual(self.float_nml, test_nml)
        self.assert_write(test_nml, 'float_target.nml')

    def test_string(self):
        test_nml = f90nml.read('string.nml')
        self.assertEqual(self.string_nml, test_nml)
        self.assert_write(test_nml, 'string_target.nml')

    def test_string_multiline(self):
        test_nml = f90nml.read('string_multiline.nml')
        self.assertEqual(self.string_multiline_nml, test_nml)

    def test_string_multiline_records(self):
        for eol in ('\n', '\r\n', '\r'):
            for quote in ("'", '"'):
                for left, right in (('A', 'B'), ('A ', ' B')):
                    text = '&g value={0}{1}{2}{3}{0} /'.format(
                        quote, left, eol, right)
                    expected = {'g': {'value': left + right}}
                    self.assertEqual(f90nml.reads(text), expected)
                    self.assertEqual(f90nml.read(StringIO(text)), expected)

    def test_string_multiline_patch(self):
        text = "&g\n value='A \r\n B'\n other=1\n/\n"
        output = StringIO()
        nml = f90nml.patch(StringIO(text), {'g': {'other': 2}}, output)
        self.assertEqual(nml, {'g': {'value': 'A  B', 'other': 2}})
        self.assertEqual(output.getvalue(), text.replace('other=1', 'other=2'))

    def test_string_multiline_roundtrip(self):
        nml = f90nml.Namelist({'g': {'value': 'ABCD'}})
        nml.split_strings = True
        nml.column_width = 14
        output = StringIO()
        nml.write(output)
        self.assertIn("'A\nBCD'", output.getvalue())
        self.assertEqual(f90nml.reads(output.getvalue()), nml)

    def test_string_special_chars(self):
        nml = f90nml.reads("&g\n    note = 'a\tb'\n/\n")
        self.assertEqual(nml['g']['note'], 'a\tb')
        self.assertEqual(len(nml['g']['note']), 3)
        serialized = str(nml)
        self.assertIn("'a\tb'", serialized)
        self.assertNotIn('\\t', serialized)
        roundtrip = f90nml.reads(serialized)
        self.assertEqual(roundtrip, nml)
        self.assertEqual(len(roundtrip['g']['note']), 3)

        control_cases = [
            ('\t', ('\\t',)),
            ('\ta\t', ('\\t',)),
            ("a\t'b'", ('\\t',)),
            ('a\t"b"', ('\\t',)),
            ('a\t\'b\'"c', ('\\t',)),
            ('a\x00b', ('\\x00',)),
            ('a\x07b', ('\\x07',)),
            ('a\x08b', ('\\x08',)),
            ('a\x0bb', ('\\x0b',)),
            ('a\x0cb', ('\\x0c',)),
        ]
        for sample, forbidden in control_cases:
            case_nml = f90nml.Namelist({'g': {'value': sample}})
            case_text = str(case_nml)
            for escape_seq in forbidden:
                self.assertNotIn(escape_seq, case_text)
            self.assertEqual(f90nml.reads(case_text), case_nml)

        unicode_cases = [
            (u'\u6771\u4eac\u3000\u5927\u962a', ('\\u3000', '\\xe3')),
            (u'a\u00a0b', ('\\xa0', '\\xc2')),
            (u'a\u200bb', ('\\u200b', '\\xe2')),
        ]
        for raw, forbidden in unicode_cases:
            value = raw if sys.version_info[0] >= 3 else raw.encode('utf-8')
            case_nml = f90nml.Namelist({'g': {'value': value}})
            case_text = str(case_nml)
            self.assertIn(value, case_text)
            for escape_seq in forbidden:
                self.assertNotIn(escape_seq, case_text)
            self.assertEqual(f90nml.reads(case_text), case_nml)

        empty_nml = f90nml.Namelist()
        self.assertEqual(
            empty_nml._f90str(u'\u6771\u4eac\u3000\u5927\u962a'),
            u"'\u6771\u4eac\u3000\u5927\u962a'"
        )
        self.assertEqual(
            empty_nml._f90str(u"a'b\u3000c"),
            u'"a\'b\u3000c"'
        )

        class CustomStr(str):
            pass

        self.assertEqual(empty_nml._f90str(CustomStr('a\tb')), "'a\tb'")
        self.assertEqual(empty_nml._f90str(123), "'123'")

    def test_string_backslashes_and_quotes(self):
        samples = [
            '',
            'C:\\Temp\\',
            "a\\'b",
            'a\\"b',
            "a\\'b\"c",
            r'a\tb',
            r'a\nb',
            'a\\\\b',
        ]
        for sample in samples:
            nml = f90nml.Namelist({'g': {'value': sample}})
            self.assertEqual(f90nml.reads(str(nml)), nml)

        literal_escape = f90nml.Namelist({'g': {'value': r'a\tb'}})
        actual_tab = f90nml.Namelist({'g': {'value': 'a\tb'}})
        self.assertNotEqual(str(literal_escape), str(actual_tab))
        rt_escape = f90nml.reads(str(literal_escape))
        rt_tab = f90nml.reads(str(actual_tab))
        self.assertEqual(rt_escape, literal_escape)
        self.assertEqual(rt_tab, actual_tab)
        self.assertEqual(len(rt_escape['g']['value']), 4)
        self.assertEqual(len(rt_tab['g']['value']), 3)

    def test_string_line_breaks_rejected(self):
        for bad in ('\n', '\r', 'a\nb', 'a\rb', 'a\r\nb'):
            nml = f90nml.Namelist({'g': {'value': bad}})
            self.assertRaises(ValueError, str, nml)
            self.assertRaises(ValueError, nml.write, StringIO())
            self.assertRaises(
                ValueError,
                f90nml.patch,
                StringIO("&g\n value = 'ok'\n/\n"),
                {'g': {'value': bad}},
                StringIO()
            )

    def test_string_special_chars_patch_and_collections(self):
        raw_unicode = u'\u6771\u4eac\u3000\u5927\u962a'
        uni_val = (
            raw_unicode if sys.version_info[0] >= 3
            else raw_unicode.encode('utf-8')
        )
        src = "&g\n    note = 'old'\n/\n"
        patch = {
            'g': {
                'note': 'a\tb',
                'added': uni_val,
                'path': 'C:\\Temp\\',
            }
        }
        output = StringIO()
        f90nml.patch(StringIO(src), patch, output)
        patched_text = output.getvalue()
        self.assertIn("'a\tb'", patched_text)
        self.assertIn(uni_val, patched_text)
        self.assertIn("'C:\\Temp\\'", patched_text)
        self.assertNotIn('\\t', patched_text)
        self.assertEqual(f90nml.reads(patched_text), patch)

        arr_nml = f90nml.Namelist({
            'g': {
                'items': ['a\tb', "c\t'd'", 'C:\\Temp\\'],
                'rep': ['a\tb', 'a\tb'],
            }
        })
        arr_nml.repeat_counter = True
        arr_out = StringIO()
        arr_nml.write(arr_out)
        arr_text = arr_out.getvalue()
        self.assertIn("2*'a\tb'", arr_text)
        self.assertNotIn('\\t', arr_text)
        self.assertEqual(f90nml.reads(arr_text), arr_nml)

        split_nml = f90nml.Namelist({
            'g': {
                'tabbed': 'alpha\tbeta\tgamma\tdelta\tepsilon',
                'spaced': uni_val + ' ' + uni_val + ' ' + uni_val,
            }
        })
        split_nml.split_strings = True
        split_nml.column_width = 24
        split_out = StringIO()
        split_nml.write(split_out)
        split_text = split_out.getvalue()
        self.assertNotIn('\\t', split_text)
        self.assertNotIn('\\u3000', split_text)
        self.assertEqual(f90nml.reads(split_text), split_nml)

    def test_dtype(self):
        test_nml = f90nml.read('dtype.nml')
        self.assertEqual(self.dtype_nml, test_nml)
        self.assert_write(test_nml, 'dtype_target.nml')

    def test_array_section_component_forms(self):
        cases = {
            's(1:2)%flag = .true., .false.':
                [{'flag': True}, {'flag': False}],
            's(:)%flag = .true., .false.':
                [{'flag': True}, {'flag': False}],
            's(1:5:2)%x = 10.0, 30.0, 50.0':
                [{'x': 10.0}, None, {'x': 30.0}, None, {'x': 50.0}],
            's(1:2)%inner%foo = 1.0, 2.0':
                [{'inner': {'foo': 1.0}}, {'inner': {'foo': 2.0}}],
        }
        for text, expected in cases.items():
            nml = f90nml.reads("&g\n  {0}\n/\n".format(text))
            self.assertEqual({'g': {'s': expected}}, nml, msg=text)

    def test_array_section_component_null_update(self):
        for values, expected in [(', 2', [10, 2]),
                                 ('2*', [10, 20]),
                                 ('0,', [0, 20])]:
            nml = f90nml.reads(
                '&g s(1:2)%foo = 10, 20 s(1:2)%FOO = {0} /'
                .format(values))
            self.assertEqual(
                {'g': {'s': [{'foo': v} for v in expected]}}, nml)
            self.assertEqual(nml, f90nml.reads(str(nml)))

    def test_array_section_component_nested_null_update(self):
        nml = f90nml.reads(
            '&g s(1:3)%inner%foo = 10, 20, 30 '
            's(1:3:2)%inner%foo = , 0 /')
        self.assertEqual(
            {'g': {'s': [{'inner': {'foo': v}} for v in [10, 20, 0]]}},
            nml)
        self.assertEqual(nml, f90nml.reads(str(nml)))

    def test_array_section_component_logical_null_update(self):
        nml = f90nml.reads(
            '&g s(1:2)%flag = .true., .true. '
            's(1:2)%flag = , .false. /')
        self.assertEqual(
            {'g': {'s': [{'flag': True}, {'flag': False}]}}, nml)
        self.assertEqual(nml, f90nml.reads(str(nml)))

    def test_array_section_component_unset_null(self):
        nml = f90nml.reads('&g s(1:2)%foo = , 2 /')
        self.assertEqual(
            {'g': {'s': [{'foo': None}, {'foo': 2}]}}, nml)

    def test_array_section_component_edge_cases(self):
        # Higher index first -> lower index second
        nml = f90nml.reads(
            '&g\n'
            "  v(2)%x = 2\n"
            "  v(1)%attr = 'a'\n"
            '/\n'
        )
        self.assertEqual({'g': {'v': [{'attr': 'a'}, {'x': 2}]}}, nml)

        # Indexing an intermediate component of a section is unsupported.
        self.assertRaises(
            ValueError,
            f90nml.reads,
            '&g\n  a(1:2)%inner(3)%foo = 1.0, 2.0\n/\n',
        )

    def test_ieee(self):
        test_nml = f90nml.read('ieee.nml')

        # NaN values cannot be tested for equality, so explicitly test values
        self.assertTrue(set(test_nml) == set(self.ieee_nml))
        for grp in test_nml:
            self.assertTrue(set(test_nml[grp]) == set(self.ieee_nml[grp]))
            for key in test_nml[grp]:
                ieee_grp, test_grp = self.ieee_nml[grp], test_nml[grp]
                if key.endswith('_nan'):
                    self.assertTrue(math.isnan(test_grp[key]))
                else:
                    self.assertTrue(ieee_grp[key], test_grp[key])

        self.assert_write(test_nml, 'ieee_target.nml')

    def test_dtype_case(self):
        test_nml = f90nml.read('dtype_case.nml')
        self.assertEqual(self.dtype_case_nml, test_nml)
        self.assert_write(test_nml, 'dtype_case_target.nml')

    def test_bcast(self):
        test_nml = f90nml.read('bcast.nml')
        self.assertEqual(self.bcast_nml, test_nml)
        self.assert_write(test_nml, 'bcast_target.nml')

    def test_comment(self):
        test_nml = f90nml.read('comment.nml')
        self.assertEqual(self.comment_nml, test_nml)
        self.assert_write(test_nml, 'comment_target.nml')

    def test_comment_alt(self):
        parser = f90nml.Parser()
        parser.comment_tokens = '#'
        test_nml = parser.read('comment_alt.nml')
        self.assertEqual(self.comment_alt_nml, test_nml)

    def test_cogroup(self):
        test_nml = f90nml.read('cogroup.nml')
        self.assertEqual(self.cogroup_nml, test_nml)
        self.assert_write(test_nml, 'cogroup_target.nml')
        # Test str() output
        with open('cogroup_target.nml') as nml_file:
            cogroup_str = ''.join(nml_file.readlines()).rstrip('\n')
        self.assertEqual(str(test_nml), cogroup_str)

    def test_cogroup_keys(self):
        test_nml = f90nml.read('cogroup.nml')
        keys = [
            'cogroup_nml',
            'cogroup_nml',
            'case_check_nml',
            'case_check_nml',
        ]
        nml_keys = [
            '_grp_cogroup_nml_0',
            '_grp_cogroup_nml_1',
            '_grp_case_check_nml_0',
            '_grp_case_check_nml_1',
        ]
        self.assertEqual(list(test_nml.keys()), keys)
        self.assertEqual(list(k._key for k in test_nml.keys()), nml_keys)

    def test_cogroup_ord(self):
        test_nml = f90nml.read('cogroup_ord.nml')
        self.assertEqual(self.cogroup_ord_nml, test_nml)
        self.assert_write(test_nml, 'cogroup_ord.nml')

    def test_cogroup_grp_set(self):
        test_nml = f90nml.read('cogroup.nml')
        test_nml['cogroup_nml'][0] = {'z': 3}
        self.assertEqual(self.cogroup_set_nml, test_nml)

    def test_cogroup_del(self):
        test_nml = f90nml.read('cogroup.nml')
        del test_nml['cogroup_nml']
        self.assertEqual(self.cogroup_del_nml, test_nml)

    def test_cogroup_grp_del(self):
        test_nml = f90nml.read('cogroup.nml')

        # Delete one cogroup
        del test_nml['cogroup_nml'][0]
        # NOTE: Cogroup equivalence still broken, this is a weaker test.
        self.assertEqual([{'x': 2}], test_nml['cogroup_nml'])

        # Delete all cogroups
        del test_nml['cogroup_nml'][0]
        self.assertEqual(self.cogroup_del_nml, test_nml)

    def test_cogroup_create(self):
        test_nml = f90nml.Namelist()
        test_nml.create_cogroup('foo')
        self.assertEqual(test_nml._cogroups, {'foo': []})

        # Attempt to re-add the existing test
        test_nml.create_cogroup('foo')
        self.assertEqual(test_nml._cogroups, {'foo': []})

        # Now try adding to a pre-existing cogroup
        test_nml.add_cogroup('foo', {'x': 1})
        # NOTE: Cogroup equivalence still broken, this is a weaker test.
        self.assertEqual([{'x': 1}], test_nml['foo'])

    def test_cogroup_set_from_cogrp(self):
        cogrp_nml = f90nml.read('cogroup.nml')
        test_nml = f90nml.Namelist()
        test_nml['cogroup_nml'] = cogrp_nml['cogroup_nml']
        test_nml['CASE_CHECK_nml'] = cogrp_nml['CASE_CHECK_nml']
        # NOTE: Cogroup equivalence still broken, this just checks usage.

    def test_cogroup_patch(self):
        cogrp_nml = f90nml.read('cogroup.nml')
        cg_patch = {'cogroup_nml': {'x': 3, '_index': 1}}
        cogrp_nml.patch(cg_patch)
        # NOTE: Cogroup equivalence still broken, this is a weaker test.
        self.assertEqual({'x': 3}, cogrp_nml['cogroup_nml'][1])

    def test_cogroup_update(self):
        cogrp_nml = f90nml.read('cogroup.nml')
        cg_patch = {'cogroup_nml': {'x': 3}}
        cogrp_nml.patch(cg_patch)
        # NOTE: Cogroup equivalence still broken, this is a weaker test.
        self.assertEqual({'x': 3}, cogrp_nml['cogroup_nml'][1])

    def test_cogroup_update_error(self):
        cogrp_nml = f90nml.read('cogroup.nml')
        cg_patch = [1, 2, 3]
        self.assertRaises(NotImplementedError,
                cogrp_nml['cogroup_nml'].update, cg_patch)

    def test_cogroup_patch_cogrp(self):
        cogrp_nml = f90nml.Namelist()
        cogrp_nml['cogroup_nml'] = {'x': 1}
        cg_patch = f90nml.Namelist()
        cg_patch.create_cogroup('cogroup_nml')
        cg_patch.add_cogroup('cogroup_nml', {'x': 3})
        cg_patch.add_cogroup('cogroup_nml', {'x': 4})
        cogrp_nml.patch(cg_patch)
        self.assertEqual([{'x': 3}, {'x': 4}], cogrp_nml['cogroup_nml'])

    def test_cogroup_patch_plain_group(self):
        # A one-group cogroup patch over a plain group of the target updates
        #   it, rather than leaving it beside an empty duplicate.
        nml = f90nml.reads('&foo x = 1 /')
        cg_patch = f90nml.reads('&foo x = 2 /')
        cg_patch.create_cogroup('foo')
        nml.patch(cg_patch)
        self.assertEqual([{'x': 2}], nml['foo'])

    def test_cogroup_patch_nml(self):
        cogrp_nml = f90nml.read('cogroup.nml')
        cg_patch = f90nml.Namelist(cogroup_nml={'x': 3})
        cogrp_nml.patch(cg_patch)
        # NOTE: Cogroup equivalence still broken, this is a weaker test.
        self.assertEqual({'x': 3}, cogrp_nml['cogroup_nml'][1])

    def test_cogroup_patch_path(self):
        cg_patch = f90nml.Namelist()
        cg_patch.create_cogroup('cogroup_nml')
        cg_patch.add_cogroup('cogroup_nml', {'x': 3})
        cg_patch.add_cogroup('cogroup_nml', {'x': 4})
        f90nml.patch('cogroup.nml', cg_patch, 'tmp.nml')
        test_nml = f90nml.read('tmp.nml')
        ref_nml = f90nml.Namelist()
        ref_nml['cogroup_nml'] = {'x': 3}
        ref_nml.add_cogroup('cogroup_nml', {'x': 4})
        ref_nml['case_check_nml'] = {'y': 1}
        ref_nml.add_cogroup('case_check_nml', {'y': 2})
        try:
            self.assertEqual(ref_nml, test_nml)
        finally:
            os.remove('tmp.nml')

    def test_cogroup_patch_new_group(self):
        # cogroup.nml has no &new_nml, so the whole patch is left over.
        cg_patch = f90nml.Namelist()
        cg_patch.create_cogroup('new_nml')
        cg_patch.add_cogroup('new_nml', {'a': 1})
        cg_patch.add_cogroup('new_nml', {'a': 2})
        test_nml = f90nml.patch('cogroup.nml', cg_patch, 'tmp.nml')
        try:
            self.assertEqual([{'a': 1}, {'a': 2}], test_nml['new_nml'])
        finally:
            os.remove('tmp.nml')

    def test_key_repeat(self):
        test_nml = f90nml.read('key_repeat.nml')
        self.assertEqual(test_nml, self.key_repeat_nml)

    def test_f77(self):
        test_nml = f90nml.read('f77.nml')
        self.assertEqual(self.f77_nml, test_nml)
        self.assert_write(test_nml, 'f77_target.nml')

    def test_dollar(self):
        test_nml = f90nml.read('dollar.nml')
        self.assertEqual(self.dollar_nml, test_nml)
        self.assert_write(test_nml, 'dollar_target.nml')

    def test_multiline(self):
        test_nml = f90nml.read('multiline.nml')
        self.assertEqual(self.multiline_nml, test_nml)
        self.assert_write(test_nml, 'multiline.nml')

    def test_multiline_index(self):
        test_nml = f90nml.read('multiline_index.nml')
        self.assertEqual(self.multiline_nml, test_nml)
        self.assert_write(test_nml, 'multiline_index.nml')

    def test_long_varname(self):
        test_nml = f90nml.read('types.nml')
        test_nml.column_width = 10
        self.assert_write(test_nml, 'types_col10.nml')

    def test_long_string(self):
        test_nml = f90nml.read('long_string.nml')
        self.assertEqual(self.long_string_nml, test_nml)
        test_nml.split_strings = True
        self.assert_write(test_nml, 'long_string_target.nml')

        self.assertRaises(TypeError, setattr, test_nml, 'split_strings', 123)

    def test_ext_token(self):
        test_nml = f90nml.read('ext_token.nml')
        self.assertEqual(self.ext_token_nml, test_nml)

    def test_write_existing_file(self):
        tmp_fname = 'tmp.nml'
        open(tmp_fname, 'w').close()
        test_nml = f90nml.read('empty.nml')
        self.assertRaises(IOError, test_nml.write, tmp_fname)
        os.remove(tmp_fname)

    def test_pop_key(self):
        test_nml = f90nml.read('empty.nml')
        test_nml.pop('empty_nml')
        self.assertEqual(test_nml, f90nml.namelist.Namelist())

    def test_patch_paths(self):
        patch_nml = f90nml.read('types_patch.nml')
        f90nml.patch('types.nml', patch_nml, 'tmp.nml')
        test_nml = f90nml.read('tmp.nml')
        try:
            self.assertEqual(test_nml, patch_nml)
        finally:
            os.remove('tmp.nml')

    def test_patch_files(self):
        patch_nml = f90nml.read('types_patch.nml')
        with open('types.nml') as f_in:
            with open('tmp.nml', 'w') as f_out:
                f90nml.patch(f_in, patch_nml, f_out)
                self.assertFalse(f_in.closed)
                self.assertFalse(f_out.closed)
        try:
            test_nml = f90nml.read('tmp.nml')
            self.assertEqual(test_nml, patch_nml)
        finally:
            os.remove('tmp.nml')

    def test_patch_case(self):
        patch_nml = f90nml.read('types_patch.nml')
        f90nml.patch('types_uppercase.nml', patch_nml, 'tmp.nml')
        test_nml = f90nml.read('tmp.nml')
        try:
            self.assertEqual(test_nml, patch_nml)
        finally:
            os.remove('tmp.nml')

    def test_patch_typeerror(self):
        self.assertRaises(TypeError, f90nml.patch, 'types.nml', 'xyz',
                          'tmp.nml')

    def test_patch_list(self):
        f90nml.patch('list_patch.nml', self.list_patch_nml, 'tmp.nml')
        test_nml = f90nml.read('tmp.nml')
        try:
            self.assertEqual(test_nml, self.list_patch_nml)
        finally:
            os.remove('tmp.nml')

    def test_repatch(self):
        f90nml.patch('repatch.nml', self.repatch_nml, 'tmp.nml')
        test_nml = f90nml.read('tmp.nml')
        try:
            self.assertEqual(test_nml, self.repatch_nml)
        finally:
            os.remove('tmp.nml')

    def test_default_patch(self):
        patch_nml = f90nml.read('types_patch.nml')
        f90nml.patch('types.nml', patch_nml)
        test_nml = f90nml.read('types.nml~')
        try:
            self.assertEqual(test_nml, patch_nml)
        finally:
            os.remove('types.nml~')

        # The above behavior is only for paths, not files
        with open('types.nml') as nml_file:
            self.assertRaises(ValueError, f90nml.patch, nml_file, patch_nml)

    def test_patch_null(self):
        try:
            f90nml.patch('types.nml', {}, 'tmp.nml')
            self.assert_file_equal('types.nml', 'tmp.nml')
        finally:
            os.remove('tmp.nml')

    def test_no_selfpatch(self):
        patch_nml = f90nml.read('types_patch.nml')
        self.assertRaises(ValueError, f90nml.patch,
                          'types.nml', patch_nml, 'types.nml')

    def test_comment_patch(self):
        nml = {'comment_nml': {'v_cmt_inline': 456}}
        try:
            f90nml.patch('comment.nml', nml, 'tmp.nml')
            self.assert_file_equal('comment_patch.nml', 'tmp.nml')
        finally:
            os.remove('tmp.nml')

    def test_parser_default_index(self):
        parser = f90nml.Parser()

        parser.default_start_index = 1
        test_nml = parser.read('default_index.nml')
        self.assertEqual(self.default_one_index_nml, test_nml)

        parser.default_start_index = 0
        test_nml = parser.read('default_index.nml')
        self.assertEqual(self.default_zero_index_nml, test_nml)

    def test_global_index(self):
        parser = f90nml.Parser()
        parser.global_start_index = 1
        test_nml = parser.read('global_index.nml')
        self.assertEqual(self.global_index_nml, test_nml)

    def test_parser_default_index_multidimensional(self):
        for start in (0, -2, 3):
            for row_major in (False, True):
                for sparse in (False, True):
                    parser = f90nml.Parser()
                    parser.default_start_index = start
                    parser.row_major = row_major
                    parser.sparse_arrays = sparse
                    text = '&n a({0}:{1},:)=1,2,3,4 /'.format(
                        start, start + 1)
                    nml = parser.reads(text)
                    expected = ([[1, 3], [2, 4]] if row_major else
                                [[1, 2], [3, 4]])
                    self.assertEqual(nml['n']['a'], expected)

    def test_parser_default_index_implicit_first_axis(self):
        for start in (0, -2, 3):
            parser = f90nml.Parser()
            parser.default_start_index = start
            text = '&n a(:{1},{0}:{1})=1,2,3,4 /'.format(start, start + 1)
            nml = parser.reads(text)
            self.assertEqual(nml['n']['a'], [[1, 2], [3, 4]])

    def test_parser_default_index_three_dimensions(self):
        parser = f90nml.Parser()
        parser.default_start_index = 0
        nml = parser.reads('&n a(0:1,:1,:)=1,2,3,4,5,6,7,8 /')
        self.assertEqual(nml['n']['a'],
                         [[[1, 2], [3, 4]], [[5, 6], [7, 8]]])

    def test_parser_default_index_explicit_bounds(self):
        for start in (0, -2, 3):
            parser = f90nml.Parser()
            parser.default_start_index = start
            nml = parser.reads('&n a(1:2,2:3)=1,2,3,4 /')
            self.assertEqual(nml['n']['a'], [[1, 2], [3, 4]])
            self.assertEqual(nml['n'].start_index['a'], [1, 2])

    def test_parser_default_index_global_padding(self):
        parser = f90nml.Parser()
        parser.default_start_index = 0
        parser.global_start_index = -1
        nml = parser.reads('&n a(0:1,:1)=1,2,3,4 /')
        self.assertEqual(nml['n']['a'],
                         [[None, None, None], [None, 1, 2], [None, 3, 4]])
        self.assertEqual(nml['n'].start_index['a'], [-1, -1])

    def test_findex_default_index(self):
        bounds = [(None, 2, None), (None, 2, None)]
        fidx = FIndex(bounds, default_start_index=0)
        self.assertEqual(list(fidx), [[0, 0], [1, 0], [0, 1], [1, 1]])
        self.assertEqual(fidx.first, [None, None])
        self.assertEqual(list(FIndex(bounds)), [[1, 1]])

    def test_namelist_default_index(self):
        d = {'x_nml': {'x': [1, 2, 3]}}
        test_nml = f90nml.Namelist(d, default_start_index=1)
        # TODO: Check value

    def test_namelist_default_index_multidimensional(self):
        data = [[0, 1, 2], [3, 4, 5]]
        for start in (-2, -1, 0, 1, 3):
            nml = f90nml.Namelist({'n': {'a': data}},
                                  default_start_index=start)
            expected = ('&n\n    a({0}:{1},{0}) = 0, 1, 2\n'
                        '    a({0}:{1},{2}) = 3, 4, 5\n/').format(
                            start, start + 2, start + 1)
            self.assertEqual(str(nml), expected)
            parsed = f90nml.reads(str(nml))
            self.assertEqual(parsed['n']['a'], data)
            self.assertEqual(parsed['n'].start_index['a'], [start, start])

    def test_namelist_default_index_three_dimensions(self):
        data = [[[1, 2], [3, 4]], [[5, 6], [7, 8]]]
        for start in (-2, 0, 3):
            nml = f90nml.Namelist({'n': {'a': data}},
                                  default_start_index=start)
            parsed = f90nml.reads(str(nml))
            self.assertEqual(parsed['n']['a'], data)
            self.assertEqual(parsed['n'].start_index['a'], [start] * 3)

    def test_namelist_default_index_explicit_bounds(self):
        nml = f90nml.reads('&n a(4:5,-2:-1)=1,2,3,4 /')
        original = str(nml)
        nml.default_start_index = 0
        self.assertEqual(str(nml), original)

    def test_namelist_default_index_missing_bounds(self):
        for text, expected in (('&n a(:2,4:5)=1,2,3,4 /', [None, 4]),
                               ('&n a(4:5,:)=1,2,3,4 /', [4, 0])):
            nml = f90nml.reads(text)
            nml.default_start_index = 0
            parsed = f90nml.reads(str(nml))
            self.assertEqual(parsed['n']['a'], [[1, 2], [3, 4]])
            self.assertEqual(parsed['n'].start_index['a'], expected)

    def test_namelist_default_index_unset(self):
        nml = f90nml.Namelist({'n': {'a': [[1, 2], [3, 4]]}})
        self.assertEqual(str(nml),
                         '&n\n    a(:,1) = 1, 2\n    a(:,2) = 3, 4\n/')

    def test_index_syntax(self):
        self.assertRaises(ValueError, f90nml.read, 'index_empty.nml')
        self.assertRaises(ValueError, f90nml.read, 'index_bad.nml')
        self.assertRaises(ValueError, f90nml.read, 'index_bad_start.nml')
        self.assertRaises(ValueError, f90nml.read, 'index_empty_end.nml')
        self.assertRaises(ValueError, f90nml.read, 'index_bad_end.nml')
        self.assertRaises(ValueError, f90nml.read, 'index_empty_stride.nml')
        self.assertRaises(ValueError, f90nml.read, 'index_bad_stride.nml')
        self.assertRaises(ValueError, f90nml.read, 'index_zero_stride.nml')

    def test_bad_start_index(self):
        nml = f90nml.Namelist()
        self.assertRaises(TypeError, setattr, nml, 'start_index', 'abc')
        self.assertRaises(TypeError, setattr, nml, 'default_start_index',
                          'abc')

    def test_iter_in_getitem(self):
        d = {'a': {'b': 1.}}
        nml = f90nml.Namelist(d)
        self.assertEqual(nml[('a', 'b')], 1.)
        self.assertEqual(nml[['a', 'b']], 1.)
        self.assertEqual(nml['a']['b'], 1.)

    def test_groups(self):
        d = {'a': {'b': 1.}}
        nml = f90nml.Namelist(d)
        key, value = next(nml.groups())
        self.assertEqual(key, ('a', 'b'))
        self.assertEqual(value, 1.)

    def test_f90repr(self):
        nml = f90nml.Namelist()
        self.assertEqual(nml._f90repr(1), '1')
        self.assertEqual(nml._f90repr(1.), '1.0')
        self.assertEqual(nml._f90repr(1+2j), '(1.0, 2.0)')
        self.assertEqual(nml._f90repr(True), '.true.')
        self.assertEqual(nml._f90repr(False), '.false.')
        self.assertEqual(nml._f90repr('abc'), "'abc'")

        for ptype in ({}, [], set()):
            self.assertRaises(ValueError, nml._f90repr, ptype)

    def test_pybool(self):
        for fstr_true in ('true', '.true.', 't', '.t.'):
            self.assertEqual(pybool(fstr_true), True)

        for fstr_false in ('false', '.false.', 'f', '.f.'):
            self.assertEqual(pybool(fstr_false), False)

        for fstr_true in ('ture', '.t'):
            self.assertEqual(pybool(fstr_true, strict_logical=False), True)

        for fstr_false in ('flase', '.f'):
            self.assertEqual(pybool(fstr_false, strict_logical=False), False)

        for fstr in ('ture', '.t', 'flase', '.f'):
            self.assertRaises(ValueError, pybool, fstr)

        for fstr in ('g', '.', 'xyz'):
            self.assertRaises(ValueError, pybool, fstr, strict_logical=False)

    def test_close_patch_on_error(self):
        patch = {'tmp_nml': {'tmp_val': 0}}
        self.assertRaises(ValueError, f90nml.patch, 'index_empty.nml', patch,
                                                    'tmp.nml')
        os.remove('tmp.nml')

    def test_indent(self):
        test_nml = f90nml.read('types.nml')

        test_nml.indent = 2
        self.assert_write(test_nml, 'types_indent_2.nml')

        test_nml.indent = '\t'
        self.assert_write(test_nml, 'types_indent_tab.nml')

        self.assertRaises(ValueError, setattr, test_nml, 'indent', -4)
        self.assertRaises(ValueError, setattr, test_nml, 'indent', 'xyz')
        self.assertRaises(TypeError, setattr, test_nml, 'indent', [1, 2, 3])

    def test_column_width(self):
        test_nml = f90nml.read('multiline.nml')
        test_nml.column_width = 40
        self.assert_write(test_nml, 'multiline_colwidth.nml')

        self.assertRaises(ValueError, setattr, test_nml, 'column_width', -1)
        self.assertRaises(TypeError, setattr, test_nml, 'column_width', 'xyz')

    def test_end_comma(self):
        test_nml = f90nml.read('types.nml')
        test_nml.end_comma = True
        self.assert_write(test_nml, 'types_end_comma.nml')

        self.assertRaises(TypeError, setattr, test_nml, 'end_comma', 'xyz')

    def test_uppercase(self):
        test_nml = f90nml.read('types.nml')
        test_nml.uppercase = True
        self.assert_write(test_nml, 'types_uppercase.nml')

        self.assertRaises(TypeError, setattr, test_nml, 'uppercase', 'xyz')

    def test_index_spacing(self):
        test_nml = f90nml.read('multidim.nml')
        test_nml.index_spacing = True

        self.assertEqual(test_nml.index_spacing, True)
        self.assert_write(test_nml, 'multidim_idx_space.nml')

        self.assertRaises(TypeError, setattr, test_nml, 'index_spacing', 123)

    def test_assign_spacing(self):
        test_nml = f90nml.read('types.nml')
        test_nml.assign_spacing = False
        self.assert_write(test_nml, 'types_assign_spacing.nml')

        self.assertRaises(TypeError, setattr, test_nml, 'assign_spacing', 'xyz')

    def test_float_format(self):
        test_nml = f90nml.read('float.nml')
        test_nml.float_format = '.3f'
        self.assert_write(test_nml, 'float_format.nml')

        self.assertRaises(TypeError, setattr, test_nml, 'float_format', 123)

    def test_logical_repr(self):
        parser = f90nml.Parser()
        parser.strict_logical = False
        test_nml = parser.read('logical.nml')
        test_nml.true_repr = 'T'
        test_nml.false_repr = 'F'

        self.assertEqual(test_nml.false_repr, test_nml.logical_repr[0])
        self.assertEqual(test_nml.true_repr, test_nml.logical_repr[1])
        self.assert_write(test_nml, 'logical_repr.nml')

        test_nml.logical_repr = 'F', 'T'
        self.assert_write(test_nml, 'logical_repr.nml')

        self.assertRaises(TypeError, setattr, test_nml, 'true_repr', 123)
        self.assertRaises(TypeError, setattr, test_nml, 'false_repr', 123)
        self.assertRaises(ValueError, setattr, test_nml, 'true_repr', 'xyz')
        self.assertRaises(ValueError, setattr, test_nml, 'false_repr', 'xyz')
        self.assertRaises(TypeError, setattr, test_nml, 'logical_repr', 'xyz')
        self.assertRaises(ValueError, setattr, test_nml, 'logical_repr', [])

    def test_findex_iteration(self):
        rng = [(None, 5, None)]
        fidx = iter(FIndex(rng))

        for i, j in enumerate(fidx, start=1):
            self.assertEqual(i, j[0])

    def test_dict_write(self):
        self.assert_write(self.types_nml, 'types_dict.nml')

    def test_dict_assign(self):
        test_nml = f90nml.Namelist()
        test_nml['dict_group'] = {'a': 1, 'b': 2}
        try:
            test_nml.write('tmp.nml')
        finally:
            os.remove('tmp.nml')

    def test_todict_preserves_complex_array(self):
        nml = f90nml.reads('&config values = (1, 2), (3, 4) /')
        group = nml['config']
        original = str(nml)

        converted = group.todict(complex_tuple=True)

        self.assertEqual(converted, {
            'values': [[1.0, 2.0], [3.0, 4.0]],
            '_complex': ['values'],
        })
        self.assertEqual(group['values'], [1+2j, 3+4j])
        self.assertEqual(group.todict(complex_tuple=True), converted)
        self.assertEqual(str(nml), original)
        self.assertEqual(f90nml.Namelist(converted), group)

    def test_todict_preserves_derived_type_array(self):
        nml = f90nml.reads('&config points(1)%x = 1, points(3)%x = 3 /')
        group = nml['config']
        points = list(group['points'])
        original = str(nml)

        converted = group.todict()

        self.assertEqual(converted['points'], [{'x': 1}, None, {'x': 3}])
        self.assertNotIsInstance(converted['points'][0], f90nml.Namelist)
        for actual, expected in zip(group['points'], points):
            self.assertIs(actual, expected)
        self.assertEqual(group.todict(), converted)
        self.assertEqual(str(nml), original)
        self.assertEqual(f90nml.Namelist(converted), group)

    def test_del_item(self):
        test_nml = f90nml.read('types.nml')
        del1 = copy.deepcopy(self.types_nml)
        del del1['types_nml']['v_integer']
        del2 = copy.deepcopy(del1)
        del del2['types_nml']['v_float']

        del test_nml['types_nml']['v_integer']
        self.assertEqual(del1, test_nml)

        # Case-insensitive del
        del test_nml['types_nml']['V_Float']
        self.assertEqual(del2, test_nml)

    def test_winfmt(self):
        test_nml = f90nml.read('winfmt.nml')
        self.assertEqual(self.winfmt_nml, test_nml)

    def test_eof_no_cr(self):
        test_nml = f90nml.read('no_eol_in_eof.nml')
        # TODO: Test values

    def test_namelist_patch(self):
        nml = f90nml.Namelist({
            'a_nml': {
                'x': 1,
                'y': 2,
            }
        })

        # Check overwriting values
        nml.patch({'a_nml': {'x': 3}})

        self.assertEqual(nml['a_nml']['x'], 3)
        self.assertEqual(nml['a_nml']['y'], 2)

        # Check appending values doesn't remove previous
        nml.patch({'a_nml': {'z': 5}})

        self.assertEqual(nml['a_nml']['x'], 3)
        self.assertEqual(nml['a_nml']['y'], 2)
        self.assertEqual(nml['a_nml']['z'], 5)

        # Check adding a new section also works
        nml.patch({
            'b_nml': {'q': 33},
            'a_nml': {'z': 4}
        })

        self.assertEqual(nml['a_nml']['z'], 4)
        self.assertEqual(nml['b_nml']['q'], 33)
        self.assertRaises(KeyError, nml['b_nml'].__getitem__, 'z')

    def test_sorted_output(self):
        test_nml = f90nml.read('types.nml')
        self.assert_write(test_nml, 'types_sorted.nml', sort=True)

    def test_extern_cmt(self):
        test_nml = f90nml.read('extern_cmt.nml')
        self.assertEqual(self.extern_cmt_nml, test_nml)

    def test_print_nml(self):
        nml = f90nml.read('types.nml')

        stdout = StringIO()
        print(nml, file=stdout)
        stdout.seek(0)
        source_str = stdout.read()
        stdout.close()

        with open('types.nml') as target:
            target_str = target.read()

        self.assertEqual(source_str, target_str)

    def test_print_group(self):
        nml = f90nml.read('types.nml')

        stdout = StringIO()
        print(nml['types_nml'], file=stdout)
        stdout.seek(0)
        source_str = stdout.read().rstrip('\n')
        stdout.close()

        target_str = repr(nml['types_nml'])

        self.assertEqual(source_str, target_str)

    def test_gen_dtype(self):
        d = {'dtype_nml': {'a': [{'b': 1, 'c': 2}, {'b': 3, 'c': 4}]}}
        nml = f90nml.Namelist(d)
        out = StringIO()
        print(nml, file=out)
        # TODO: Check output
        out.close()

    def test_gen_multidim(self):
        d = {'md_nml': {'x': [[1, 2, 3], [4, 5, 6], [7, 8, 9]]}}
        nml = f90nml.Namelist(d)
        out = StringIO()
        print(nml, file=out)
        # TODO: Check output
        out.close()

    if has_numpy:
        def test_numpy_write(self):
            self.assert_write(self.numpy_nml, 'numpy_types.nml')

        def test_numpy_0d_write(self):
            self.assert_write(self.numpy_0d_nml, 'numpy_0d.nml')

    def test_read_string(self):
        test_nml = f90nml.reads(
            '&types_nml'
            ' v_integer = 1'
            ' v_float = 1.0'
            ' v_complex = (1.0, 2.0)'
            ' v_logical = .true.'
            ' v_string = \'Hello\''
            '/'
        )
        self.assertEqual(self.types_nml, test_nml)

    # CLI tests
    def test_cli_help(self):
        cmd = ['f90nml']
        self.get_cli_output(cmd)

    def test_cli_read(self):
        cmd = ['f90nml', 'types.nml']
        source_str = self.get_cli_output(cmd)

        with open('types.nml') as target:
            target_str = target.read()
            self.assertEqual(source_str, target_str)

    def test_cli_dtype_roundtrip(self):
        cmd = ['f90nml', 'dtype.nml']
        source_str = self.get_cli_output(cmd)

        with open('dtype_target.nml') as target:
            target_str = target.read()
            self.assertEqual(source_str, target_str)

    def test_cli_gen(self):
        cmd = ['f90nml', '-g', 'gen_nml', '-v', 'x=1']
        source_str = self.get_cli_output(cmd)

        with open('gen.nml') as target:
            target_str = target.read()

        self.assertEqual(source_str, target_str)

    def test_cli_replace(self):
        cmd = ['f90nml', '-g', 'types_nml', '-v', 'v_integer=5',
               '-v', 'v_logical=.false.', 'types.nml']
        source_str = self.get_cli_output(cmd)

        with open('types_cli_set.nml') as target:
            target_str = target.read()

        self.assertEqual(source_str, target_str)

    def test_cli_replace_no_group(self):
        cmd = ['f90nml', '-v', 'v_integer=5', '-v', 'v_logical=.false.',
               'types.nml']
        source_str = self.get_cli_output(cmd)

        # TODO: Check stderr
        error_str = ("f90nml: warning: Assuming variables are in group "
                     "'types_nml'.\n")

        with open('types_cli_set.nml') as target:
            target_str = target.read()
            self.assertEqual(source_str, target_str)

    def test_cli_variable_requires_group(self):
        expected = ('f90nml: error: no namelist groups in input; '
                    'specify a group with --group.\n')
        for input_args in ([], ['empty_file']):
            cmd = ['f90nml', '-v', 'foo=1'] + input_args
            self.assertEqual(self.get_cli_output(cmd, get_stderr=True),
                             expected)

    def test_cli_replace_write(self):
        cmd = ['f90nml', '-g', 'types_nml', '-v', 'v_integer=5',
               '-v', 'v_logical=.false.', 'types.nml', 'tmp.nml']
        self.get_cli_output(cmd)

        with open('tmp.nml') as source:
            with open('types_cli_set.nml') as target:
                source_str = source.read()
                target_str = target.read()

        self.assertEqual(source_str, target_str)

    def test_cli_patch(self):
        cmd = ['f90nml', '-p', '-g', 'comment_nml', '-v', 'v_cmt_inline=456',
               'comment.nml']
        source_str = self.get_cli_output(cmd)

        with open('comment_patch.nml') as target:
            target_str = target.read()

        self.assertEqual(source_str, target_str)

    def test_cli_bad_format(self):
        cmd = ['f90nml', '-f', 'blah', 'types.nml']
        source_str = self.get_cli_output(cmd, get_stderr=True)
        # TODO: Automate the format list
        target_str = ("f90nml: error: format must be one of the following: "
                      "('json', 'yaml', 'nml')\n")

        self.assertEqual(source_str, target_str)

    def test_cli_json_write(self):
        cmd = ['f90nml', 'types.nml', 'tmp.json']
        out = self.get_cli_output(cmd)

        self.assert_file_equal('types.json', 'tmp.json')

        # TODO: These are just throwaway tests that need to be moved after the
        # sorting issues have been sorted
        cmd = ['f90nml', 'vector.nml', 'tmp.json']
        out = self.get_cli_output(cmd)

        cmd = ['f90nml', 'dtype.nml', 'tmp.json']
        out = self.get_cli_output(cmd)

        os.remove('tmp.json')

    def test_cli_json_fmt(self):
        cmd = ['f90nml', '-f', 'json', 'types.nml']
        source_str = self.get_cli_output(cmd)

        with open('types.json') as target:
            target_str = target.read()

        self.assertEqual(source_str, target_str)

    def test_cli_json_read(self):
        cmd = ['f90nml', 'types.json']
        source_str = self.get_cli_output(cmd)
        # TODO: Check output after resolving the ordering issue

        # Quickly test some of the list features
        cmd = ['f90nml', 'vector.json']
        source_str = self.get_cli_output(cmd)

    def test_cli_json_patch_fail(self):
        error_str = 'f90nml: error: Only namelist files can be patched.\n'

        # JSON input patch
        cmd = ['f90nml', '-p', '-v', 'steps=432', 'types.json']
        source_str = self.get_cli_output(cmd, get_stderr=True)
        self.assertEqual(source_str, error_str)

        # JSON output patch
        cmd = ['f90nml', '-p', '-v', 'steps=432', 'config.nml', 'tmp.json']
        source_str = self.get_cli_output(cmd, get_stderr=True)
        self.assertEqual(source_str, error_str)

    if has_yaml:
        def test_cli_yaml_write(self):
            cmd = ['f90nml', 'types.nml', 'tmp.yaml']
            out = self.get_cli_output(cmd)

            self.assert_file_equal('types.yaml', 'tmp.yaml')
            os.remove('tmp.yaml')

        def test_cli_yaml_read(self):
            cmd = ['f90nml', 'types.yaml']
            source_str = self.get_cli_output(cmd)
            # TODO: Check output after resolving the ordering issue

        def test_cli_yaml_cogroup_write(self):
            cmd = ['f90nml', 'cogroup.nml', 'tmp.yaml']
            out = self.get_cli_output(cmd)

            self.assert_file_equal('cogroup.yaml', 'tmp.yaml')
            os.remove('tmp.yaml')

        def test_yaml_cogroup_read(self):
            with open('cogroup.yaml') as yaml_file:
                nml_dict = yaml.safe_load(yaml_file)

            test_nml = f90nml.Namelist(nml_dict)
            # TODO: Check output after resolving the ordering issue
            # self.assertEqual(test_nml, self.cogroup_nml)

    def test_cli_missing_yaml(self):
        orig_has_yaml = f90nml.cli.has_yaml
        f90nml.cli.has_yaml = False

        cmd = ['f90nml', 'types.yaml']
        source_str = self.get_cli_output(cmd, get_stderr=True)

        target_str = (
            'f90nml: error: YAML module could not be found.\n'
            '  To enable YAML support, install PyYAML or use the f90nml[yaml] '
            'package.\n'
        )
        self.assertEqual(source_str, target_str)

        f90nml.cli.has_yaml = orig_has_yaml

    def test_check_repeat_flag(self):
        nml = f90nml.Namelist()
        self.assertFalse(nml.repeat_counter)

    def test_set_repeat_flag(self):
        nml = f90nml.Namelist()
        nml.repeat_counter = True
        self.assertTrue(nml.repeat_counter)

    def test_set_repeat_flag_incorrect(self):
        nml = f90nml.Namelist()
        with self.assertRaises(TypeError):
            nml.repeat_counter = 'Hello'

    # TODO fails in _var_strings
    # def test_repeat_empty(self):
        # nml_dict = {'a':{'b' : []}}
        # nml = f90nml.Namelist(nml_dict)
        # nml.repeat = True
        # out = StringIO()
        # print(nml, file=out)
        # out.seek(0)
        # line1 = out.readline()
        # line2 = out.readline()
        # self.assertEqual(line2.lstrip(), 'b = 1, 2, 3\n')

    def test_repeat_scalar(self):
        nml = f90nml.Namelist({'a': {'b': 1}})
        nml.repeat_counter = True
        out = StringIO()
        print(nml, file=out)
        out.seek(0)
        line1 = out.readline()
        line2 = out.readline()
        self.assertEqual(line2.lstrip(), 'b = 1\n')

    def test_repeat_single(self):
        nml_dict = {'a': {'b': [1]}}
        nml = f90nml.Namelist(nml_dict)
        nml.repeat_counter = True
        out = StringIO()
        print(nml, file=out)
        out.seek(0)
        line1 = out.readline()
        line2 = out.readline()
        self.assertEqual(line2.lstrip(), 'b = 1\n')

    def test_repeat_no_consecutive(self):
        nml_dict = {'a': {'b': [1, 2, 3]}}
        nml = f90nml.Namelist(nml_dict)
        nml.repeat_counter = True
        out = StringIO()
        print(nml, file=out)
        out.seek(0)
        line1 = out.readline()
        line2 = out.readline()
        self.assertEqual(line2.lstrip(), 'b = 1, 2, 3\n')

    def test_repeat_middle_consecutive(self):
        nml_dict = {'a': {'b': [1, 2, 2, 3]}}
        nml = f90nml.Namelist(nml_dict)
        nml.repeat_counter = True
        out = StringIO()
        print(nml, file=out)
        out.seek(0)
        line1 = out.readline()
        line2 = out.readline()
        self.assertEqual(line2.lstrip(), 'b = 1, 2*2, 3\n')

    def test_repeat_beginning_consecutive(self):
        nml_dict = {'a': {'b': [1, 1, 2, 3]}}
        nml = f90nml.Namelist(nml_dict)
        nml.repeat_counter = True
        out = StringIO()
        print(nml, file=out)
        out.seek(0)
        line1 = out.readline()
        line2 = out.readline()
        self.assertEqual(line2.lstrip(), 'b = 2*1, 2, 3\n')

    def test_repeat_end_consecutive(self):
        nml_dict = {'a': {'b': [1, 2, 3, 3]}}
        nml = f90nml.Namelist(nml_dict)
        nml.repeat_counter = True
        out = StringIO()
        print(nml, file=out)
        out.seek(0)
        line1 = out.readline()
        line2 = out.readline()
        self.assertEqual(line2.lstrip(), 'b = 1, 2, 2*3\n')

    def test_repeat_consecutive_repeating(self):
        nml_dict = {'a': {'b': [1, 1, 2, 3, 1, 1, 1]}}
        nml = f90nml.Namelist(nml_dict)
        nml.repeat_counter = True
        out = StringIO()
        print(nml, file=out)
        out.seek(0)
        line1 = out.readline()
        line2 = out.readline()
        self.assertEqual(line2.lstrip(), 'b = 2*1, 2, 3, 3*1\n')

    def test_repeat_all_repeating(self):
        nml_dict = {'a': {'b': [1, 1, 1, 1, 1]}}
        nml = f90nml.Namelist(nml_dict)
        nml.repeat_counter = True
        out = StringIO()
        print(nml, file=out)
        out.seek(0)
        line1 = out.readline()
        line2 = out.readline()
        self.assertEqual(line2.lstrip(), 'b = 5*1\n')

    def test_repeat_repeating_float(self):
        nml_dict = {'a': {'b': [1.0, 1.0, 2.0, 0.3]}}
        nml = f90nml.Namelist(nml_dict)
        nml.repeat_counter = True
        out = StringIO()
        print(nml, file=out)
        out.seek(0)
        line1 = out.readline()
        line2 = out.readline()
        self.assertEqual(line2.lstrip(), 'b = 2*1.0, 2.0, 0.3\n')

    def test_repeat_repeating_complex(self):
        nml_dict = {'a': {'b': [1+2j, 1+2j, 3j]}}
        nml = f90nml.Namelist(nml_dict)
        nml.repeat_counter = True
        out = StringIO()
        print(nml, file=out)
        out.seek(0)
        line1 = out.readline()
        line2 = out.readline()
        self.assertEqual(line2.lstrip(), 'b = 2*(1.0, 2.0), (0.0, 3.0)\n')

    def test_repeat_repeating_logical(self):
        nml_dict = {'a': {'b': [True, True, False]}}
        nml = f90nml.Namelist(nml_dict)
        nml.repeat_counter = True
        out = StringIO()
        print(nml, file=out)
        out.seek(0)
        line1 = out.readline()
        line2 = out.readline()
        self.assertEqual(line2.lstrip(), "b = 2*.true., .false.\n")

    def test_end_uppercase(self):
        test_nml = f90nml.read('end_uppercase.nml')
        self.assertEqual(test_nml, {'end_token_uppercase': {'a': 1},
                                    'last_grp': {'a': 1}})

    # Failed namelist parsing
    # NOTE: This is a very weak test, since '& x=1' / will pass
    def test_grp_token_end(self):
        self.assertRaises(ValueError, f90nml.reads, '&')

    def test_no_group_name(self):
        self.assertRaises(ValueError, f90nml.reads, '& /')

    def test_empty_grp_no_end(self):
        self.assertRaises(ValueError, f90nml.reads, '&end')

    def test_string_grp_no_end(self):
        self.assertRaises(ValueError, f90nml.reads, '&a_nml x = 1')

    def test_file_grp_no_end(self):
        self.assertRaises(ValueError, f90nml.read, 'grp_no_end.nml')

    def test_file_first_grp_no_end(self):
        self.assertRaises(ValueError, f90nml.read, 'first_grp_no_end.nml')

    def test_file_first_grp_no_end_dollar(self):
        self.assertRaises(ValueError, f90nml.read, 'first_grp_no_end_dollar.nml')

    def test_findex_str(self):
        idx = FIndex(bounds=[(1, 4, 1)])
        s = str(idx)
        self.assertIn('FIndex', s)
        self.assertIn('start=', s)

    def test_join_attr_unexpected_kwarg(self):
        from f90nml.namelist import _join_attr
        self.assertRaises(TypeError, _join_attr, 'a', 'b', bogus=1)

    def test_get_array_stride(self):
        from f90nml.namelist import _get_array_stride
        # len < 2
        self.assertIsNone(_get_array_stride([0]))
        # stride <= 1
        self.assertIsNone(_get_array_stride([0, 1]))
        # irregular
        self.assertIsNone(_get_array_stride([0, 2, 3]))
        # valid stride
        self.assertEqual(_get_array_stride([0, 2, 4]), 2)

    def test_complex_signed_imag(self):
        nml_str = (
            '&complex_nml\n'
            '    z_neg = (1.0, -2.0)\n'
            '    z_pos = (1.0, +2.0)\n'
            '    z_nospace = (-1.0,-2.0)\n'
            '    z_exp = (1.0d0, -2.5d-3)\n'
            '    z_no_e = (1.0-100, -2.0-100)\n'
            '/\n'
        )
        nml = f90nml.reads(nml_str)
        self.assertEqual(nml['complex_nml']['z_neg'], complex(1.0, -2.0))
        self.assertEqual(nml['complex_nml']['z_pos'], complex(1.0, 2.0))
        self.assertEqual(nml['complex_nml']['z_nospace'], complex(-1.0, -2.0))
        self.assertEqual(nml['complex_nml']['z_exp'], complex(1.0, -2.5e-3))
        self.assertEqual(nml['complex_nml']['z_no_e'],
                         complex(1e-100, -2e-100))

        self.assertEqual(pyfloat(' -2.0 '), -2.0)
        self.assertEqual(pycomplex('( -1.0, -2.0 )'), complex(-1.0, -2.0))

        out = StringIO()
        nml.write(out)
        self.assertEqual(f90nml.reads(out.getvalue()), nml)


if __name__ == '__main__':
    if os.path.isfile('tmp.nml'):
        os.remove('tmp.nml')
    unittest.main()
