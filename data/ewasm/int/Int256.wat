(module
  (type $t0 (func (param i32) (result i32)))
  (type $t1 (func (param i32)))
  (type $t2 (func (param i32 i32) (result i32)))
  (type $t3 (func (param i32 i32)))
  (type $t4 (func (param i32 i32 i32)))
  (type $t5 (func))
  (type $t6 (func (param i32 i32 i32 i32)))
  (type $t7 (func (param i32 i32 i32 i32 i32 i32)))
  (type $t8 (func (param i32 i32 i32 i32 i32)))
  (type $t9 (func (param i32 i32 i32) (result i32)))
  (type $t10 (func (result i32)))
  (type $t11 (func (param i32 i32 i32 i32) (result i32)))
  (type $t12 (func (param i64)))
  (type $t13 (func (result i64)))
  (type $t14 (func (param i64 i64)))
  (type $t15 (func (param i64) (result i32)))
  (type $t16 (func (param i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32)))
  (type $t17 (func (param i32 i32 i64)))
  (type $t18 (func (param i64 i64) (result i32)))
  (type $t19 (func (param i32 i64 i32 i32 i64) (result i32)))
  (import "env" "GCLEvent_Exception" (func $GCLEvent_Exception (type $t3)))
  (import "env" "GCLReleaseBigint" (func $GCLReleaseBigint (type $t12)))
  (import "env" "GCLCreateBigint" (func $GCLCreateBigint (type $t13)))
  (import "env" "GCLBigintAssignInt64" (func $GCLBigintAssignInt64 (type $t14)))
  (import "env" "GCLTransaction_GetSuppliedTokensCount" (func $GCLTransaction_GetSuppliedTokensCount (type $t10)))
  (import "env" "GCLTransaction_GetSuppliedToken" (func $GCLTransaction_GetSuppliedToken (type $t17)))
  (import "env" "GCLReportOrphanToken" (func $GCLReportOrphanToken (type $t14)))
  (import "env" "GCLBigintCompare" (func $GCLBigintCompare (type $t18)))
  (import "env" "GCLBigintGetEmbeddedSize" (func $GCLBigintGetEmbeddedSize (type $t15)))
  (import "env" "GCLDebugPrintBufferAppendSerializedData" (func $GCLDebugPrintBufferAppendSerializedData (type $t4)))
  (import "env" "GCLDebugPrintOutputBuffer" (func $GCLDebugPrintOutputBuffer (type $t1)))
  (import "env" "GCLLongInt_Compare_256" (func $GCLLongInt_Compare_256 (type $t2)))
  (import "env" "GCLLongInt_Sub_256" (func $GCLLongInt_Sub_256 (type $t4)))
  (import "env" "GCLLongInt_IsSign_256" (func $GCLLongInt_IsSign_256 (type $t0)))
  (import "env" "GCLLongInt_Add_256" (func $GCLLongInt_Add_256 (type $t4)))
  (import "env" "GCLLongInt_Div_256" (func $GCLLongInt_Div_256 (type $t4)))
  (import "env" "GCLLongInt_Mul_256" (func $GCLLongInt_Mul_256 (type $t4)))
  (import "env" "GCLLongInt_IsZero_256" (func $GCLLongInt_IsZero_256 (type $t0)))
  (import "env" "GCLLongInt_Mod_256" (func $GCLLongInt_Mod_256 (type $t4)))
  (import "wasi_snapshot_preview1" "proc_exit" (func $__wasi_proc_exit (type $t1)))
  (import "env" "malloc" (func $malloc (type $t0)))
  (import "env" "free" (func $free (type $t1)))
  (import "env" "__stack_pointer" (global $__stack_pointer (mut i32)))
  (import "env" "__memory_base" (global $__memory_base i32))
  (import "env" "__table_base" (global $__table_base i32))
  (import "env" "memory" (memory $env.memory 256 32768))
  (import "env" "__indirect_function_table" (table $env.__indirect_function_table 45 funcref))
  (func $__wasm_call_ctors (type $t5)
    nop)
  (func $__wasm_apply_data_relocs (type $t5)
    (local $l0 i32) (local $l1 i32) (local $l2 i32) (local $l3 i32) (local $l4 i32) (local $l5 i32) (local $l6 i32) (local $l7 i32) (local $l8 i32) (local $l9 i32) (local $l10 i32)
    global.get $__memory_base
    i32.const 1420
    i32.add
    local.tee $l0
    global.get $__memory_base
    i32.const 1700
    i32.add
    local.tee $l1
    i32.store
    global.get $__memory_base
    i32.const 1424
    i32.add
    global.get $__memory_base
    i32.const 257
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1428
    i32.add
    global.get $__memory_base
    i32.const 1972
    i32.add
    local.tee $l6
    i32.store
    global.get $__memory_base
    i32.const 1436
    i32.add
    local.get $l0
    i32.store
    global.get $__memory_base
    i32.const 1440
    i32.add
    global.get $GOT.func.internal.std::runtime_error::~runtime_error__
    i32.store
    global.get $__memory_base
    i32.const 1444
    i32.add
    global.get $__table_base
    i32.const 3
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1448
    i32.add
    global.get $__table_base
    i32.const 4
    i32.add
    local.tee $l8
    i32.store
    global.get $__memory_base
    i32.const 1456
    i32.add
    global.get $__memory_base
    i32.const 1480
    i32.add
    local.tee $l0
    i32.store
    global.get $__memory_base
    i32.const 1460
    i32.add
    global.get $__table_base
    i32.const 5
    i32.add
    local.tee $l3
    i32.store
    global.get $__memory_base
    i32.const 1464
    i32.add
    global.get $__table_base
    i32.const 6
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1468
    i32.add
    global.get $__table_base
    i32.const 7
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1472
    i32.add
    global.get $__table_base
    i32.const 8
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1476
    i32.add
    global.get $__table_base
    i32.const 9
    i32.add
    i32.store
    local.get $l0
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1484
    i32.add
    global.get $__memory_base
    i32.const 281
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1488
    i32.add
    global.get $__memory_base
    i32.const 1580
    i32.add
    local.tee $l0
    i32.store
    global.get $__memory_base
    i32.const 1496
    i32.add
    global.get $__memory_base
    i32.const 1520
    i32.add
    local.tee $l2
    i32.store
    global.get $__memory_base
    i32.const 1500
    i32.add
    local.get $l3
    i32.store
    global.get $__memory_base
    i32.const 1504
    i32.add
    global.get $__table_base
    i32.const 10
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1508
    i32.add
    global.get $__table_base
    i32.const 11
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1512
    i32.add
    global.get $__table_base
    i32.const 12
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1516
    i32.add
    global.get $__table_base
    i32.const 13
    i32.add
    i32.store
    local.get $l2
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1524
    i32.add
    global.get $__memory_base
    i32.const 500
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1528
    i32.add
    local.get $l0
    i32.store
    global.get $__memory_base
    i32.const 1536
    i32.add
    global.get $__memory_base
    i32.const 1560
    i32.add
    local.tee $l2
    i32.store
    global.get $__memory_base
    i32.const 1540
    i32.add
    local.get $l3
    i32.store
    global.get $__memory_base
    i32.const 1544
    i32.add
    global.get $__table_base
    i32.const 14
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1548
    i32.add
    global.get $__table_base
    i32.const 15
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1552
    i32.add
    global.get $__table_base
    i32.const 16
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1556
    i32.add
    global.get $__table_base
    i32.const 17
    i32.add
    i32.store
    local.get $l2
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1564
    i32.add
    global.get $__memory_base
    i32.const 777
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1568
    i32.add
    local.get $l0
    i32.store
    global.get $__memory_base
    i32.const 1572
    i32.add
    local.tee $l2
    global.get $__memory_base
    i32.const 1660
    i32.add
    local.tee $l3
    i32.store
    global.get $__memory_base
    i32.const 1576
    i32.add
    global.get $__memory_base
    i32.const 1038
    i32.add
    i32.store
    local.get $l0
    global.get $__memory_base
    i32.const 1752
    i32.add
    local.tee $l9
    i32.store
    global.get $__memory_base
    i32.const 1584
    i32.add
    global.get $__memory_base
    i32.const 1063
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1596
    i32.add
    local.get $l2
    i32.store
    global.get $__memory_base
    i32.const 1604
    i32.add
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1608
    i32.add
    global.get $__memory_base
    i32.const 1093
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1612
    i32.add
    global.get $__memory_base
    i32.const 1984
    i32.add
    local.tee $l10
    i32.store
    global.get $__memory_base
    i32.const 1616
    i32.add
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1620
    i32.add
    global.get $__memory_base
    i32.const 1126
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1624
    i32.add
    global.get $GOT.data.internal.typeinfo_for___cxxabiv1::__shim_type_info
    i32.store
    global.get $__memory_base
    i32.const 1628
    i32.add
    local.tee $l0
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1632
    i32.add
    global.get $__memory_base
    i32.const 1160
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1636
    i32.add
    global.get $GOT.data.internal.typeinfo_for___cxxabiv1::__shim_type_info
    i32.store
    global.get $__memory_base
    i32.const 1640
    i32.add
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1644
    i32.add
    global.get $__memory_base
    i32.const 1194
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1648
    i32.add
    local.get $l0
    i32.store
    global.get $__memory_base
    i32.const 1656
    i32.add
    global.get $GOT.data.internal.typeinfo_for___cxxabiv1::__class_type_info
    i32.store
    local.get $l3
    global.get $__table_base
    i32.const 19
    i32.add
    local.tee $l0
    i32.store
    global.get $__memory_base
    i32.const 1664
    i32.add
    global.get $__table_base
    i32.const 20
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1668
    i32.add
    global.get $__table_base
    i32.const 21
    i32.add
    local.tee $l2
    i32.store
    global.get $__memory_base
    i32.const 1672
    i32.add
    global.get $__table_base
    i32.const 22
    i32.add
    local.tee $l4
    i32.store
    global.get $__memory_base
    i32.const 1676
    i32.add
    global.get $__table_base
    i32.const 23
    i32.add
    local.tee $l7
    i32.store
    global.get $__memory_base
    i32.const 1680
    i32.add
    global.get $__table_base
    i32.const 24
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1684
    i32.add
    global.get $__table_base
    i32.const 25
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1688
    i32.add
    global.get $__table_base
    i32.const 26
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1696
    i32.add
    global.get $__memory_base
    i32.const 1732
    i32.add
    local.tee $l5
    i32.store
    local.get $l1
    local.get $l0
    i32.store
    global.get $__memory_base
    i32.const 1704
    i32.add
    global.get $__table_base
    i32.const 27
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1708
    i32.add
    local.get $l2
    i32.store
    global.get $__memory_base
    i32.const 1712
    i32.add
    local.get $l4
    i32.store
    global.get $__memory_base
    i32.const 1716
    i32.add
    local.get $l7
    i32.store
    global.get $__memory_base
    i32.const 1720
    i32.add
    global.get $__table_base
    i32.const 28
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1724
    i32.add
    global.get $__table_base
    i32.const 29
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1728
    i32.add
    global.get $__table_base
    i32.const 30
    i32.add
    i32.store
    local.get $l5
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1736
    i32.add
    global.get $__memory_base
    i32.const 1230
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1740
    i32.add
    global.get $GOT.data.internal.typeinfo_for___cxxabiv1::__class_type_info
    i32.store
    global.get $__memory_base
    i32.const 1748
    i32.add
    global.get $__memory_base
    i32.const 1784
    i32.add
    local.tee $l5
    i32.store
    local.get $l9
    local.get $l0
    i32.store
    global.get $__memory_base
    i32.const 1756
    i32.add
    global.get $__table_base
    i32.const 31
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1760
    i32.add
    local.get $l2
    i32.store
    global.get $__memory_base
    i32.const 1764
    i32.add
    local.get $l4
    i32.store
    global.get $__memory_base
    i32.const 1768
    i32.add
    local.get $l7
    i32.store
    global.get $__memory_base
    i32.const 1772
    i32.add
    global.get $__table_base
    i32.const 32
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1776
    i32.add
    global.get $__table_base
    i32.const 33
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1780
    i32.add
    global.get $__table_base
    i32.const 34
    i32.add
    i32.store
    local.get $l5
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1788
    i32.add
    global.get $__memory_base
    i32.const 1267
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1792
    i32.add
    global.get $GOT.data.internal.typeinfo_for___cxxabiv1::__class_type_info
    i32.store
    global.get $__memory_base
    i32.const 1800
    i32.add
    global.get $__memory_base
    i32.const 1864
    i32.add
    local.tee $l2
    i32.store
    global.get $__memory_base
    i32.const 1804
    i32.add
    global.get $__table_base
    i32.const 2
    i32.add
    local.tee $l4
    i32.store
    global.get $__memory_base
    i32.const 1808
    i32.add
    global.get $__table_base
    i32.const 35
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1812
    i32.add
    global.get $__table_base
    i32.const 36
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1820
    i32.add
    global.get $GOT.data.internal.typeinfo_for_std::bad_array_new_length
    i32.store
    global.get $__memory_base
    i32.const 1824
    i32.add
    global.get $GOT.func.internal.std::bad_array_new_length::~bad_array_new_length__
    i32.store
    global.get $__memory_base
    i32.const 1828
    i32.add
    global.get $__table_base
    i32.const 37
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1832
    i32.add
    global.get $__table_base
    i32.const 38
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1840
    i32.add
    global.get $__memory_base
    i32.const 1856
    i32.add
    local.tee $l0
    i32.store
    global.get $__memory_base
    i32.const 1844
    i32.add
    local.get $l4
    i32.store
    global.get $__memory_base
    i32.const 1848
    i32.add
    global.get $__table_base
    i32.const 39
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1852
    i32.add
    global.get $__table_base
    i32.const 40
    i32.add
    i32.store
    local.get $l0
    local.get $l3
    i32.store
    global.get $__memory_base
    i32.const 1860
    i32.add
    global.get $__memory_base
    i32.const 1305
    i32.add
    i32.store
    local.get $l2
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1868
    i32.add
    global.get $__memory_base
    i32.const 1318
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1872
    i32.add
    local.get $l0
    i32.store
    global.get $__memory_base
    i32.const 1876
    i32.add
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1880
    i32.add
    global.get $__memory_base
    i32.const 1331
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1884
    i32.add
    local.get $l2
    i32.store
    global.get $__memory_base
    i32.const 1892
    i32.add
    global.get $__memory_base
    i32.const 1928
    i32.add
    local.tee $l2
    i32.store
    global.get $__memory_base
    i32.const 1896
    i32.add
    global.get $__table_base
    i32.const 1
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1900
    i32.add
    global.get $__table_base
    i32.const 41
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1904
    i32.add
    global.get $__table_base
    i32.const 42
    i32.add
    local.tee $l4
    i32.store
    global.get $__memory_base
    i32.const 1912
    i32.add
    local.get $l6
    i32.store
    global.get $__memory_base
    i32.const 1916
    i32.add
    global.get $__table_base
    i32.store
    global.get $__memory_base
    i32.const 1920
    i32.add
    global.get $__table_base
    i32.const 43
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1924
    i32.add
    local.get $l8
    i32.store
    local.get $l2
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1932
    i32.add
    global.get $__memory_base
    i32.const 1356
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1936
    i32.add
    local.get $l0
    i32.store
    global.get $__memory_base
    i32.const 1944
    i32.add
    global.get $GOT.data.internal.typeinfo_for_std::length_error
    i32.store
    global.get $__memory_base
    i32.const 1948
    i32.add
    global.get $GOT.func.internal.std::length_error::~length_error__
    i32.store
    global.get $__memory_base
    i32.const 1952
    i32.add
    global.get $__table_base
    i32.const 44
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1956
    i32.add
    local.get $l4
    i32.store
    global.get $__memory_base
    i32.const 1960
    i32.add
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1964
    i32.add
    global.get $__memory_base
    i32.const 1372
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1968
    i32.add
    local.get $l2
    i32.store
    local.get $l6
    local.get $l1
    i32.store
    global.get $__memory_base
    i32.const 1976
    i32.add
    global.get $__memory_base
    i32.const 1389
    i32.add
    i32.store
    global.get $__memory_base
    i32.const 1980
    i32.add
    local.get $l0
    i32.store
    local.get $l10
    local.get $l3
    i32.store
    global.get $__memory_base
    i32.const 1988
    i32.add
    global.get $__memory_base
    i32.const 1407
    i32.add
    i32.store)
  (func $__wasm_apply_global_relocs (type $t5)
    global.get $__table_base
    global.set $GOT.func.internal.std::runtime_error::~runtime_error__
    global.get $__table_base
    i32.const 1
    i32.add
    global.set $GOT.func.internal.std::length_error::~length_error__
    global.get $__memory_base
    i32.const 1960
    i32.add
    global.set $GOT.data.internal.typeinfo_for_std::length_error
    global.get $__memory_base
    i32.const 1940
    i32.add
    global.set $GOT.data.internal.vtable_for_std::length_error
    global.get $__table_base
    i32.const 2
    i32.add
    global.set $GOT.func.internal.std::bad_array_new_length::~bad_array_new_length__
    global.get $__memory_base
    i32.const 1876
    i32.add
    global.set $GOT.data.internal.typeinfo_for_std::bad_array_new_length
    global.get $__memory_base
    i32.const 1836
    i32.add
    global.set $GOT.data.internal.vtable_for_std::exception
    global.get $__memory_base
    i32.const 1888
    i32.add
    global.set $GOT.data.internal.vtable_for_std::logic_error
    global.get $__memory_base
    i32.const 1908
    i32.add
    global.set $GOT.data.internal.vtable_for_std::runtime_error
    global.get $__memory_base
    i32.const 2016
    i32.add
    global.set $GOT.data.internal.__cxa_new_handler
    global.get $__memory_base
    i32.const 1616
    i32.add
    global.set $GOT.data.internal.typeinfo_for___cxxabiv1::__class_type_info
    global.get $__memory_base
    i32.const 1604
    i32.add
    global.set $GOT.data.internal.typeinfo_for___cxxabiv1::__shim_type_info
    global.get $__memory_base
    i32.const 1640
    i32.add
    global.set $GOT.data.internal.typeinfo_for___cxxabiv1::__pointer_type_info
    global.get $__memory_base
    i32.const 1796
    i32.add
    global.set $GOT.data.internal.vtable_for_std::bad_alloc
    global.get $__memory_base
    i32.const 1816
    i32.add
    global.set $GOT.data.internal.vtable_for_std::bad_array_new_length
    global.get $__memory_base
    i32.const 2020
    i32.add
    global.set $GOT.data.internal.__THREW__
    global.get $__memory_base
    i32.const 2024
    i32.add
    global.set $GOT.data.internal.__threwValue)
  (func $prlrt::burn_gas_unsigned_long_long_ (type $t12) (param $p0 i64)
    (local $l1 i32) (local $l2 i32) (local $l3 i32) (local $l4 i64)
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $l2
    global.set $__stack_pointer
    global.get $__memory_base
    i32.const 2000
    i32.add
    i32.load8_u
    if $I0
      local.get $p0
      global.get $__memory_base
      i32.const 1992
      i32.add
      local.tee $l1
      i64.load
      local.tee $l4
      i64.gt_u
      if $I1
        local.get $l1
        i64.const 0
        i64.store
        local.get $l2
        global.get $__memory_base
        i32.const 21
        i32.add
        call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
        local.tee $l3
        i32.const 30
        call $prlrt::gcl_exception::throw_exception_std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_const&__prlrt::ExceptionType_
        local.get $l3
        call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
        local.get $l1
        i64.load
        local.set $l4
      end
      local.get $l1
      local.get $l4
      local.get $p0
      i64.sub
      i64.store
    end
    local.get $l2
    i32.const 16
    i32.add
    global.set $__stack_pointer)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_ (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    (local $l2 i32) (local $l3 i32) (local $l4 i32) (local $l5 i32)
    local.get $p1
    call $strlen
    local.set $l2
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $l3
    global.set $__stack_pointer
    block $B0
      local.get $l2
      i32.const -17
      i32.le_u
      if $I1
        block $B2
          local.get $l2
          i32.const 11
          i32.lt_u
          if $I3
            local.get $p0
            local.get $l2
            call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__set_short_size_unsigned_long_
            local.get $p0
            local.set $l4
            br $B2
          end
          local.get $p0
          local.get $l2
          call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__recommend_unsigned_long_
          i32.const 1
          i32.add
          local.tee $l5
          call $operator_new_unsigned_long_
          local.tee $l4
          call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__set_long_pointer_char*_
          local.get $p0
          local.get $l5
          call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__set_long_cap_unsigned_long_
          local.get $p0
          local.get $l2
          call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__set_long_size_unsigned_long_
        end
        local.get $l4
        local.get $p1
        local.get $l2
        call $std::__2::char_traits<char>::copy_char*__char_const*__unsigned_long_
        local.get $l3
        i32.const 0
        i32.store8 offset=15
        local.get $l2
        local.get $l4
        i32.add
        local.get $l3
        i32.const 15
        i32.add
        call $std::__2::char_traits<char>::assign_char&__char_const&_
        local.get $l3
        i32.const 16
        i32.add
        global.set $__stack_pointer
        br $B0
      end
      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__throw_length_error___const
      unreachable
    end
    local.get $p0)
  (func $prlrt::gcl_exception::throw_exception_std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_const&__prlrt::ExceptionType_ (type $t3) (param $p0 i32) (param $p1 i32)
    (local $l2 i32) (local $l3 i32)
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $l3
    global.set $__stack_pointer
    local.get $p0
    i32.load
    local.get $p0
    local.get $p0
    i32.load8_s offset=11
    i32.const 0
    i32.lt_s
    select
    local.get $p1
    call $GCLEvent_Exception
    call $__cxa_allocate_exception
    local.set $l2
    local.get $l3
    local.get $p0
    i32.load
    local.get $p0
    local.get $p0
    i32.load8_s offset=11
    i32.const 0
    i32.lt_s
    select
    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
    local.set $l3
    global.get $GOT.data.internal.vtable_for_std::runtime_error
    local.set $p0
    local.get $l2
    call $std::exception::exception__
    local.tee $l2
    local.get $p0
    i32.const 8
    i32.add
    i32.store
    local.get $l2
    i32.const 4
    i32.add
    local.get $l3
    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__get_pointer___const
    call $std::__2::__libcpp_refstring::__libcpp_refstring_char_const*_
    local.get $l2
    local.get $p1
    i32.store16 offset=8
    local.get $l2
    global.get $__memory_base
    i32.const 1440
    i32.add
    i32.store
    local.get $l2
    call $__cxa_throw
    unreachable)
  (func $prlrt::burn_gas_function_call__ (type $t5)
    global.get $__memory_base
    i32.const 2004
    i32.add
    i32.load
    i64.load16_u offset=76
    call $prlrt::burn_gas_unsigned_long_long_)
  (func $prlrt::__prlt_token::__prlt_token__ (type $t0) (param $p0 i32) (result i32)
    (local $l1 i32) (local $l2 i32) (local $l3 i32)
    i32.const 32
    call $operator_new_unsigned_long_
    local.tee $l1
    i64.const 0
    i64.store
    local.get $l1
    i32.const 8
    i32.add
    call $prlrt::__prlt_bigint::__prlt_bigint_long_long_
    drop
    local.get $l1
    i32.const 0
    i32.store8 offset=24
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $l2
    global.set $__stack_pointer
    local.get $p0
    local.get $l1
    i32.store
    i32.const 16
    call $operator_new_unsigned_long_
    local.tee $l3
    local.get $l1
    i32.store offset=12
    local.get $l3
    global.get $__memory_base
    i32.const 1460
    i32.add
    i32.store
    local.get $l3
    i64.const 0
    i64.store offset=4 align=4
    local.get $p0
    local.get $l3
    i32.store offset=4
    local.get $l2
    i32.const 0
    i32.store offset=8
    local.get $l2
    i32.load offset=8
    local.set $l1
    local.get $l2
    i32.const 0
    i32.store offset=8
    local.get $l1
    if $I0
      local.get $l1
      call $std::__2::default_delete<prlrt::____token_impl>::operator___prlrt::____token_impl*__const
    end
    local.get $l2
    i32.const 16
    i32.add
    global.set $__stack_pointer
    local.get $p0)
  (func $prlrt::__prlt_bigint::gas_coefficient___const (type $t0) (param $p0 i32) (result i32)
    local.get $p0
    i64.load
    call $GCLBigintGetEmbeddedSize
    i32.const 3
    i32.shr_u)
  (func $prlrt::__prlt_bigint::__prlt_bigint_long_long_ (type $t0) (param $p0 i32) (result i32)
    (local $l1 i64)
    local.get $p0
    i32.const 0
    i32.store offset=8
    local.get $p0
    i64.const 0
    i64.store
    local.get $p0
    call $GCLCreateBigint
    local.tee $l1
    i64.store
    local.get $l1
    i64.const 0
    call $GCLBigintAssignInt64
    local.get $p0)
  (func $Contract_chsimu_Token_6_TransactionCallEntry (type $t11) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (result i32)
    (local $l4 i32) (local $l5 i32) (local $l6 i32) (local $l7 i32) (local $l8 i32) (local $l9 i32) (local $l10 i32) (local $l11 i32) (local $l12 i32)
    global.get $__stack_pointer
    i32.const 784
    i32.sub
    local.tee $l4
    global.set $__stack_pointer
    local.get $l4
    local.get $p3
    i32.store offset=776
    local.get $l4
    local.get $p2
    i32.store offset=780
    local.get $p0
    if $I0
      i32.const 0
      local.set $p2
      global.get $__stack_pointer
      i32.const 16
      i32.sub
      local.tee $l7
      global.set $__stack_pointer
      call $GCLTransaction_GetSuppliedTokensCount
      local.set $l9
      loop $L1
        local.get $p2
        local.get $l9
        i32.eq
        if $I2
          local.get $l7
          i32.const 16
          i32.add
          global.set $__stack_pointer
        else
          local.get $p2
          local.get $l7
          i32.const 8
          i32.add
          call $prlrt::__prlt_token::__prlt_token__
          local.tee $l5
          i32.load
          local.tee $p3
          local.get $p3
          i64.load offset=8
          call $GCLTransaction_GetSuppliedToken
          block $B3
            local.get $p0
            i32.load offset=12
            local.tee $p3
            i32.load offset=4
            local.get $p3
            i32.load offset=8
            i32.ne
            if $I4
              local.get $p3
              local.get $p3
              i32.load offset=4
              local.get $l5
              call $prlrt::__prlt_token::__prlt_token_prlrt::__prlt_token_const&_
              i32.const 8
              i32.add
              i32.store offset=4
              br $B3
            end
            global.get $__stack_pointer
            i32.const 32
            i32.sub
            local.tee $l8
            global.set $__stack_pointer
            local.get $l8
            i32.const 8
            i32.add
            local.get $p3
            local.get $p3
            i32.load offset=4
            local.get $p3
            i32.load
            i32.sub
            i32.const 3
            i32.shr_s
            i32.const 1
            i32.add
            call $std::__2::vector<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>>::__recommend_unsigned_long__const
            local.get $p3
            i32.load offset=4
            local.get $p3
            i32.load
            i32.sub
            i32.const 3
            i32.shr_s
            local.get $p3
            i32.const 8
            i32.add
            call $std::__2::__split_buffer<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>&>::__split_buffer_unsigned_long__unsigned_long__std::__2::allocator<prlrt::__prlt_token>&_
            local.tee $l6
            i32.load offset=8
            local.get $l5
            call $prlrt::__prlt_token::__prlt_token_prlrt::__prlt_token_const&_
            drop
            local.get $l6
            local.get $l6
            i32.load offset=8
            i32.const 8
            i32.add
            i32.store offset=8
            local.get $p3
            local.get $l6
            call $std::__2::vector<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>>::__swap_out_circular_buffer_std::__2::__split_buffer<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>&>&_
            local.get $l6
            call $std::__2::__split_buffer<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>&>::~__split_buffer__
            local.get $l8
            i32.const 32
            i32.add
            global.set $__stack_pointer
          end
          local.get $l5
          call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
          drop
          local.get $p2
          i32.const 1
          i32.add
          local.set $p2
          br $L1
        end
      end
    end
    i32.const 1
    local.set $p3
    block $B5
      block $B6
        block $B7
          block $B8
            block $B9
              block $B10
                block $B11
                  block $B12
                    block $B13
                      block $B14
                        block $B15
                          block $B16
                            block $B17
                              block $B18
                                local.get $p1
                                br_table $B18 $B17 $B16 $B15 $B14 $B13 $B12 $B11 $B10 $B9 $B8 $B5
                              end
                              local.get $l4
                              i32.const 744
                              i32.add
                              call $prlrt::LongIntInternal<256>::LongIntInternal__
                              local.tee $p1
                              local.get $l4
                              i32.const 780
                              i32.add
                              local.get $l4
                              i32.const 776
                              i32.add
                              call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                              i32.eqz
                              br_if $B6
                              local.get $l4
                              i32.const 712
                              i32.add
                              call $prlrt::LongIntInternal<256>::LongIntInternal__
                              local.tee $p3
                              local.get $l4
                              i32.const 780
                              i32.add
                              local.get $l4
                              i32.const 776
                              i32.add
                              call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                              i32.const 1
                              i32.xor
                              local.get $l4
                              i32.load offset=776
                              i32.const 0
                              i32.ne
                              i32.or
                              local.tee $p2
                              local.get $p0
                              i32.eqz
                              i32.or
                              i32.eqz
                              if $I19
                                local.get $l4
                                i32.const -64
                                i32.sub
                                local.get $p1
                                i64.load offset=24 align=1
                                i64.store
                                local.get $l4
                                local.get $p1
                                i64.load offset=16 align=1
                                i64.store offset=56
                                local.get $l4
                                local.get $p1
                                i64.load offset=8 align=1
                                i64.store offset=48
                                local.get $l4
                                local.get $p1
                                i64.load align=1
                                i64.store offset=40
                                local.get $l4
                                local.get $p3
                                i64.load offset=8 align=1
                                i64.store offset=16
                                local.get $l4
                                local.get $p3
                                i64.load offset=16 align=1
                                i64.store offset=24
                                local.get $l4
                                local.get $p3
                                i64.load offset=24 align=1
                                i64.store offset=32
                                local.get $l4
                                local.get $p3
                                i64.load align=1
                                i64.store offset=8
                                global.get $__stack_pointer
                                i32.const 32
                                i32.sub
                                local.tee $p1
                                global.set $__stack_pointer
                                call $prlrt::burn_gas_function_call__
                                local.get $p1
                                i32.const 24
                                i32.add
                                global.get $__memory_base
                                local.tee $p2
                                i32.const 123
                                i32.add
                                call $prlrt::__prlt_string::__prlt_string_char_const*_
                                local.set $p3
                                local.get $p1
                                i32.const 16
                                i32.add
                                local.get $p2
                                i32.const 254
                                i32.add
                                call $prlrt::__prlt_string::__prlt_string_char_const*_
                                local.set $l6
                                global.get $__memory_base
                                i32.const 2004
                                i32.add
                                i32.load
                                i64.load16_u offset=14
                                i64.const 2
                                i64.shl
                                call $prlrt::burn_gas_unsigned_long_long_
                                local.get $p1
                                local.get $l4
                                i32.const 40
                                i32.add
                                local.tee $l5
                                local.get $l4
                                i32.const 8
                                i32.add
                                local.tee $l7
                                call $prlrt::____longint<_short_256>::eq_prlrt::____longint<_short_256>_const&__const
                                i32.const 1
                                i32.and
                                i32.store8 offset=8
                                i32.const 13
                                local.get $p2
                                i32.const 127
                                i32.add
                                local.tee $l8
                                local.get $l5
                                local.get $p2
                                i32.const 92
                                i32.add
                                local.tee $l5
                                local.get $p3
                                local.get $l8
                                local.get $l7
                                local.get $l5
                                local.get $l6
                                local.get $p2
                                i32.const 60
                                i32.add
                                local.get $p1
                                i32.const 8
                                i32.add
                                call $void_prlrt::__prlt___debug::__prli_print<prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___5___prlrt::__prlt_bool>_unsigned_int__char_const*__prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___5___prlrt::__prlt_bool&&__const
                                local.get $l6
                                call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                                drop
                                local.get $p3
                                call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                                drop
                                local.get $p1
                                i32.const 32
                                i32.add
                                global.set $__stack_pointer
                                i32.const 0
                                local.set $p2
                              end
                              i32.const 2
                              i32.const 0
                              local.get $p2
                              select
                              local.set $p3
                              local.get $p0
                              i32.eqz
                              br_if $B5
                              local.get $p2
                              i32.eqz
                              br_if $B7
                              br $B5
                            end
                            local.get $l4
                            i32.const 744
                            i32.add
                            call $prlrt::LongIntInternal<256>::LongIntInternal__
                            local.tee $p1
                            local.get $l4
                            i32.const 780
                            i32.add
                            local.get $l4
                            i32.const 776
                            i32.add
                            call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                            i32.eqz
                            br_if $B6
                            local.get $l4
                            i32.const 712
                            i32.add
                            call $prlrt::LongIntInternal<256>::LongIntInternal__
                            local.tee $p3
                            local.get $l4
                            i32.const 780
                            i32.add
                            local.get $l4
                            i32.const 776
                            i32.add
                            call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                            i32.const 1
                            i32.xor
                            local.get $l4
                            i32.load offset=776
                            i32.const 0
                            i32.ne
                            i32.or
                            local.tee $p2
                            local.get $p0
                            i32.eqz
                            i32.or
                            i32.eqz
                            if $I20
                              local.get $l4
                              local.get $p1
                              i64.load offset=24 align=1
                              i64.store offset=128
                              local.get $l4
                              local.get $p1
                              i64.load offset=16 align=1
                              i64.store offset=120
                              local.get $l4
                              local.get $p1
                              i64.load offset=8 align=1
                              i64.store offset=112
                              local.get $l4
                              local.get $p1
                              i64.load align=1
                              i64.store offset=104
                              local.get $l4
                              local.get $p3
                              i64.load offset=8 align=1
                              i64.store offset=80
                              local.get $l4
                              local.get $p3
                              i64.load offset=16 align=1
                              i64.store offset=88
                              local.get $l4
                              local.get $p3
                              i64.load offset=24 align=1
                              i64.store offset=96
                              local.get $l4
                              local.get $p3
                              i64.load align=1
                              i64.store offset=72
                              global.get $__stack_pointer
                              i32.const 32
                              i32.sub
                              local.tee $p1
                              global.set $__stack_pointer
                              call $prlrt::burn_gas_function_call__
                              local.get $p1
                              i32.const 24
                              i32.add
                              global.get $__memory_base
                              local.tee $p2
                              i32.const 122
                              i32.add
                              call $prlrt::__prlt_string::__prlt_string_char_const*_
                              local.set $p3
                              local.get $p1
                              i32.const 16
                              i32.add
                              local.get $p2
                              i32.const 254
                              i32.add
                              call $prlrt::__prlt_string::__prlt_string_char_const*_
                              local.set $l6
                              global.get $__memory_base
                              i32.const 2004
                              i32.add
                              i32.load
                              i64.load16_u offset=14
                              i64.const 2
                              i64.shl
                              call $prlrt::burn_gas_unsigned_long_long_
                              local.get $p1
                              local.get $l4
                              i32.const 104
                              i32.add
                              local.tee $l5
                              local.get $l4
                              i32.const 72
                              i32.add
                              local.tee $l7
                              call $prlrt::____longint<_short_256>::eq_prlrt::____longint<_short_256>_const&__const
                              i32.const 1
                              i32.xor
                              i32.const 1
                              i32.and
                              i32.store8 offset=8
                              i32.const 17
                              local.get $p2
                              i32.const 127
                              i32.add
                              local.tee $l8
                              local.get $l5
                              local.get $p2
                              i32.const 92
                              i32.add
                              local.tee $l5
                              local.get $p3
                              local.get $l8
                              local.get $l7
                              local.get $l5
                              local.get $l6
                              local.get $p2
                              i32.const 60
                              i32.add
                              local.get $p1
                              i32.const 8
                              i32.add
                              call $void_prlrt::__prlt___debug::__prli_print<prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___5___prlrt::__prlt_bool>_unsigned_int__char_const*__prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___5___prlrt::__prlt_bool&&__const
                              local.get $l6
                              call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                              drop
                              local.get $p3
                              call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                              drop
                              local.get $p1
                              i32.const 32
                              i32.add
                              global.set $__stack_pointer
                              i32.const 0
                              local.set $p2
                            end
                            i32.const 2
                            i32.const 0
                            local.get $p2
                            select
                            local.set $p3
                            local.get $p0
                            i32.eqz
                            br_if $B5
                            local.get $p2
                            i32.eqz
                            br_if $B7
                            br $B5
                          end
                          local.get $l4
                          i32.const 744
                          i32.add
                          call $prlrt::LongIntInternal<256>::LongIntInternal__
                          local.tee $p1
                          local.get $l4
                          i32.const 780
                          i32.add
                          local.get $l4
                          i32.const 776
                          i32.add
                          call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                          i32.eqz
                          br_if $B6
                          local.get $l4
                          i32.const 712
                          i32.add
                          call $prlrt::LongIntInternal<256>::LongIntInternal__
                          local.tee $p3
                          local.get $l4
                          i32.const 780
                          i32.add
                          local.get $l4
                          i32.const 776
                          i32.add
                          call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                          i32.const 1
                          i32.xor
                          local.get $l4
                          i32.load offset=776
                          i32.const 0
                          i32.ne
                          i32.or
                          local.tee $p2
                          local.get $p0
                          i32.eqz
                          i32.or
                          i32.eqz
                          if $I21
                            local.get $l4
                            local.get $p1
                            i64.load offset=24 align=1
                            i64.store offset=192
                            local.get $l4
                            local.get $p1
                            i64.load offset=16 align=1
                            i64.store offset=184
                            local.get $l4
                            local.get $p1
                            i64.load offset=8 align=1
                            i64.store offset=176
                            local.get $l4
                            local.get $p1
                            i64.load align=1
                            i64.store offset=168
                            local.get $l4
                            local.get $p3
                            i64.load offset=8 align=1
                            i64.store offset=144
                            local.get $l4
                            local.get $p3
                            i64.load offset=16 align=1
                            i64.store offset=152
                            local.get $l4
                            local.get $p3
                            i64.load offset=24 align=1
                            i64.store offset=160
                            local.get $l4
                            local.get $p3
                            i64.load align=1
                            i64.store offset=136
                            global.get $__stack_pointer
                            i32.const 32
                            i32.sub
                            local.tee $p1
                            global.set $__stack_pointer
                            call $prlrt::burn_gas_function_call__
                            local.get $p1
                            i32.const 24
                            i32.add
                            global.get $__memory_base
                            local.tee $p2
                            i32.const 125
                            i32.add
                            call $prlrt::__prlt_string::__prlt_string_char_const*_
                            local.set $p3
                            local.get $p1
                            i32.const 16
                            i32.add
                            local.get $p2
                            i32.const 254
                            i32.add
                            call $prlrt::__prlt_string::__prlt_string_char_const*_
                            local.set $l6
                            global.get $__memory_base
                            i32.const 2004
                            i32.add
                            i32.load
                            i64.load16_u offset=14
                            i64.const 2
                            i64.shl
                            call $prlrt::burn_gas_unsigned_long_long_
                            local.get $p1
                            local.get $l4
                            i32.const 168
                            i32.add
                            local.tee $l5
                            local.get $l4
                            i32.const 136
                            i32.add
                            local.tee $l7
                            call $prlrt::____longint<_short_256>::lt_prlrt::____longint<_short_256>_const&__const
                            i32.const 1
                            i32.and
                            i32.store8 offset=8
                            i32.const 21
                            local.get $p2
                            i32.const 127
                            i32.add
                            local.tee $l8
                            local.get $l5
                            local.get $p2
                            i32.const 92
                            i32.add
                            local.tee $l5
                            local.get $p3
                            local.get $l8
                            local.get $l7
                            local.get $l5
                            local.get $l6
                            local.get $p2
                            i32.const 60
                            i32.add
                            local.get $p1
                            i32.const 8
                            i32.add
                            call $void_prlrt::__prlt___debug::__prli_print<prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___5___prlrt::__prlt_bool>_unsigned_int__char_const*__prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___5___prlrt::__prlt_bool&&__const
                            local.get $l6
                            call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                            drop
                            local.get $p3
                            call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                            drop
                            local.get $p1
                            i32.const 32
                            i32.add
                            global.set $__stack_pointer
                            i32.const 0
                            local.set $p2
                          end
                          i32.const 2
                          i32.const 0
                          local.get $p2
                          select
                          local.set $p3
                          local.get $p0
                          i32.eqz
                          br_if $B5
                          local.get $p2
                          i32.eqz
                          br_if $B7
                          br $B5
                        end
                        local.get $l4
                        i32.const 744
                        i32.add
                        call $prlrt::LongIntInternal<256>::LongIntInternal__
                        local.tee $p1
                        local.get $l4
                        i32.const 780
                        i32.add
                        local.get $l4
                        i32.const 776
                        i32.add
                        call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                        i32.eqz
                        br_if $B6
                        local.get $l4
                        i32.const 712
                        i32.add
                        call $prlrt::LongIntInternal<256>::LongIntInternal__
                        local.tee $p3
                        local.get $l4
                        i32.const 780
                        i32.add
                        local.get $l4
                        i32.const 776
                        i32.add
                        call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                        i32.const 1
                        i32.xor
                        local.get $l4
                        i32.load offset=776
                        i32.const 0
                        i32.ne
                        i32.or
                        local.tee $p2
                        local.get $p0
                        i32.eqz
                        i32.or
                        i32.eqz
                        if $I22
                          local.get $l4
                          local.get $p1
                          i64.load offset=24 align=1
                          i64.store offset=256
                          local.get $l4
                          local.get $p1
                          i64.load offset=16 align=1
                          i64.store offset=248
                          local.get $l4
                          local.get $p1
                          i64.load offset=8 align=1
                          i64.store offset=240
                          local.get $l4
                          local.get $p1
                          i64.load align=1
                          i64.store offset=232
                          local.get $l4
                          local.get $p3
                          i64.load offset=8 align=1
                          i64.store offset=208
                          local.get $l4
                          local.get $p3
                          i64.load offset=16 align=1
                          i64.store offset=216
                          local.get $l4
                          local.get $p3
                          i64.load offset=24 align=1
                          i64.store offset=224
                          local.get $l4
                          local.get $p3
                          i64.load align=1
                          i64.store offset=200
                          global.get $__stack_pointer
                          i32.const 32
                          i32.sub
                          local.tee $p1
                          global.set $__stack_pointer
                          call $prlrt::burn_gas_function_call__
                          local.get $p1
                          i32.const 24
                          i32.add
                          global.get $__memory_base
                          local.tee $p2
                          i32.const 114
                          i32.add
                          call $prlrt::__prlt_string::__prlt_string_char_const*_
                          local.set $p3
                          local.get $p1
                          i32.const 16
                          i32.add
                          local.get $p2
                          i32.const 254
                          i32.add
                          call $prlrt::__prlt_string::__prlt_string_char_const*_
                          local.set $l6
                          global.get $__memory_base
                          i32.const 2004
                          i32.add
                          i32.load
                          i64.load16_u offset=14
                          i64.const 2
                          i64.shl
                          call $prlrt::burn_gas_unsigned_long_long_
                          local.get $p1
                          local.get $l4
                          i32.const 232
                          i32.add
                          local.tee $l5
                          local.get $l4
                          i32.const 200
                          i32.add
                          local.tee $l7
                          call $prlrt::____longint<_short_256>::gt_prlrt::____longint<_short_256>_const&__const
                          i32.const 1
                          i32.and
                          i32.store8 offset=8
                          i32.const 25
                          local.get $p2
                          i32.const 127
                          i32.add
                          local.tee $l8
                          local.get $l5
                          local.get $p2
                          i32.const 92
                          i32.add
                          local.tee $l5
                          local.get $p3
                          local.get $l8
                          local.get $l7
                          local.get $l5
                          local.get $l6
                          local.get $p2
                          i32.const 60
                          i32.add
                          local.get $p1
                          i32.const 8
                          i32.add
                          call $void_prlrt::__prlt___debug::__prli_print<prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___5___prlrt::__prlt_bool>_unsigned_int__char_const*__prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___5___prlrt::__prlt_bool&&__const
                          local.get $l6
                          call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                          drop
                          local.get $p3
                          call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                          drop
                          local.get $p1
                          i32.const 32
                          i32.add
                          global.set $__stack_pointer
                          i32.const 0
                          local.set $p2
                        end
                        i32.const 2
                        i32.const 0
                        local.get $p2
                        select
                        local.set $p3
                        local.get $p0
                        i32.eqz
                        br_if $B5
                        local.get $p2
                        i32.eqz
                        br_if $B7
                        br $B5
                      end
                      local.get $l4
                      i32.const 744
                      i32.add
                      call $prlrt::LongIntInternal<256>::LongIntInternal__
                      local.tee $p1
                      local.get $l4
                      i32.const 780
                      i32.add
                      local.get $l4
                      i32.const 776
                      i32.add
                      call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                      i32.eqz
                      br_if $B6
                      local.get $l4
                      i32.const 712
                      i32.add
                      call $prlrt::LongIntInternal<256>::LongIntInternal__
                      local.tee $p3
                      local.get $l4
                      i32.const 780
                      i32.add
                      local.get $l4
                      i32.const 776
                      i32.add
                      call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                      i32.const 1
                      i32.xor
                      local.get $l4
                      i32.load offset=776
                      i32.const 0
                      i32.ne
                      i32.or
                      local.tee $p2
                      local.get $p0
                      i32.eqz
                      i32.or
                      i32.eqz
                      if $I23
                        local.get $l4
                        local.get $p1
                        i64.load offset=24 align=1
                        i64.store offset=320
                        local.get $l4
                        local.get $p1
                        i64.load offset=16 align=1
                        i64.store offset=312
                        local.get $l4
                        local.get $p1
                        i64.load offset=8 align=1
                        i64.store offset=304
                        local.get $l4
                        local.get $p1
                        i64.load align=1
                        i64.store offset=296
                        local.get $l4
                        local.get $p3
                        i64.load offset=8 align=1
                        i64.store offset=272
                        local.get $l4
                        local.get $p3
                        i64.load offset=16 align=1
                        i64.store offset=280
                        local.get $l4
                        local.get $p3
                        i64.load offset=24 align=1
                        i64.store offset=288
                        local.get $l4
                        local.get $p3
                        i64.load align=1
                        i64.store offset=264
                        global.get $__stack_pointer
                        i32.const 32
                        i32.sub
                        local.tee $p1
                        global.set $__stack_pointer
                        call $prlrt::burn_gas_function_call__
                        local.get $p1
                        i32.const 24
                        i32.add
                        global.get $__memory_base
                        local.tee $p2
                        i32.const 119
                        i32.add
                        call $prlrt::__prlt_string::__prlt_string_char_const*_
                        local.set $p3
                        local.get $p1
                        i32.const 16
                        i32.add
                        local.get $p2
                        i32.const 254
                        i32.add
                        call $prlrt::__prlt_string::__prlt_string_char_const*_
                        local.set $l6
                        global.get $__memory_base
                        i32.const 2004
                        i32.add
                        i32.load
                        i64.load16_u offset=14
                        i64.const 2
                        i64.shl
                        call $prlrt::burn_gas_unsigned_long_long_
                        local.get $p1
                        local.get $l4
                        i32.const 296
                        i32.add
                        local.tee $l5
                        local.get $l4
                        i32.const 264
                        i32.add
                        local.tee $l7
                        call $prlrt::____longint<_short_256>::gt_prlrt::____longint<_short_256>_const&__const
                        i32.const 1
                        i32.xor
                        i32.const 1
                        i32.and
                        i32.store8 offset=8
                        i32.const 29
                        local.get $p2
                        i32.const 127
                        i32.add
                        local.tee $l8
                        local.get $l5
                        local.get $p2
                        i32.const 92
                        i32.add
                        local.tee $l5
                        local.get $p3
                        local.get $l8
                        local.get $l7
                        local.get $l5
                        local.get $l6
                        local.get $p2
                        i32.const 60
                        i32.add
                        local.get $p1
                        i32.const 8
                        i32.add
                        call $void_prlrt::__prlt___debug::__prli_print<prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___5___prlrt::__prlt_bool>_unsigned_int__char_const*__prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___5___prlrt::__prlt_bool&&__const
                        local.get $l6
                        call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                        drop
                        local.get $p3
                        call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                        drop
                        local.get $p1
                        i32.const 32
                        i32.add
                        global.set $__stack_pointer
                        i32.const 0
                        local.set $p2
                      end
                      i32.const 2
                      i32.const 0
                      local.get $p2
                      select
                      local.set $p3
                      local.get $p0
                      i32.eqz
                      br_if $B5
                      local.get $p2
                      i32.eqz
                      br_if $B7
                      br $B5
                    end
                    local.get $l4
                    i32.const 744
                    i32.add
                    call $prlrt::LongIntInternal<256>::LongIntInternal__
                    local.tee $p1
                    local.get $l4
                    i32.const 780
                    i32.add
                    local.get $l4
                    i32.const 776
                    i32.add
                    call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                    i32.eqz
                    br_if $B6
                    local.get $l4
                    i32.const 712
                    i32.add
                    call $prlrt::LongIntInternal<256>::LongIntInternal__
                    local.tee $p3
                    local.get $l4
                    i32.const 780
                    i32.add
                    local.get $l4
                    i32.const 776
                    i32.add
                    call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                    i32.const 1
                    i32.xor
                    local.get $l4
                    i32.load offset=776
                    i32.const 0
                    i32.ne
                    i32.or
                    local.tee $p2
                    local.get $p0
                    i32.eqz
                    i32.or
                    i32.eqz
                    if $I24
                      local.get $l4
                      local.get $p1
                      i64.load offset=24 align=1
                      i64.store offset=384
                      local.get $l4
                      local.get $p1
                      i64.load offset=16 align=1
                      i64.store offset=376
                      local.get $l4
                      local.get $p1
                      i64.load offset=8 align=1
                      i64.store offset=368
                      local.get $l4
                      local.get $p1
                      i64.load align=1
                      i64.store offset=360
                      local.get $l4
                      local.get $p3
                      i64.load offset=8 align=1
                      i64.store offset=336
                      local.get $l4
                      local.get $p3
                      i64.load offset=16 align=1
                      i64.store offset=344
                      local.get $l4
                      local.get $p3
                      i64.load offset=24 align=1
                      i64.store offset=352
                      local.get $l4
                      local.get $p3
                      i64.load align=1
                      i64.store offset=328
                      global.get $__stack_pointer
                      i32.const 32
                      i32.sub
                      local.tee $p1
                      global.set $__stack_pointer
                      call $prlrt::burn_gas_function_call__
                      local.get $p1
                      i32.const 24
                      i32.add
                      global.get $__memory_base
                      local.tee $p2
                      i32.const 116
                      i32.add
                      call $prlrt::__prlt_string::__prlt_string_char_const*_
                      local.set $p3
                      local.get $p1
                      i32.const 16
                      i32.add
                      local.get $p2
                      i32.const 254
                      i32.add
                      call $prlrt::__prlt_string::__prlt_string_char_const*_
                      local.set $l6
                      global.get $__memory_base
                      i32.const 2004
                      i32.add
                      i32.load
                      i64.load16_u offset=14
                      i64.const 2
                      i64.shl
                      call $prlrt::burn_gas_unsigned_long_long_
                      local.get $p1
                      local.get $l4
                      i32.const 360
                      i32.add
                      local.tee $l5
                      local.get $l4
                      i32.const 328
                      i32.add
                      local.tee $l7
                      call $prlrt::____longint<_short_256>::lt_prlrt::____longint<_short_256>_const&__const
                      i32.const 1
                      i32.xor
                      i32.const 1
                      i32.and
                      i32.store8 offset=8
                      i32.const 33
                      local.get $p2
                      i32.const 127
                      i32.add
                      local.tee $l8
                      local.get $l5
                      local.get $p2
                      i32.const 92
                      i32.add
                      local.tee $l5
                      local.get $p3
                      local.get $l8
                      local.get $l7
                      local.get $l5
                      local.get $l6
                      local.get $p2
                      i32.const 60
                      i32.add
                      local.get $p1
                      i32.const 8
                      i32.add
                      call $void_prlrt::__prlt___debug::__prli_print<prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___5___prlrt::__prlt_bool>_unsigned_int__char_const*__prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___5___prlrt::__prlt_bool&&__const
                      local.get $l6
                      call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                      drop
                      local.get $p3
                      call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                      drop
                      local.get $p1
                      i32.const 32
                      i32.add
                      global.set $__stack_pointer
                      i32.const 0
                      local.set $p2
                    end
                    i32.const 2
                    i32.const 0
                    local.get $p2
                    select
                    local.set $p3
                    local.get $p0
                    i32.eqz
                    br_if $B5
                    local.get $p2
                    i32.eqz
                    br_if $B7
                    br $B5
                  end
                  local.get $l4
                  i32.const 744
                  i32.add
                  call $prlrt::LongIntInternal<256>::LongIntInternal__
                  local.tee $p1
                  local.get $l4
                  i32.const 780
                  i32.add
                  local.get $l4
                  i32.const 776
                  i32.add
                  call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                  i32.eqz
                  br_if $B6
                  local.get $l4
                  i32.const 712
                  i32.add
                  call $prlrt::LongIntInternal<256>::LongIntInternal__
                  local.tee $p3
                  local.get $l4
                  i32.const 780
                  i32.add
                  local.get $l4
                  i32.const 776
                  i32.add
                  call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                  i32.const 1
                  i32.xor
                  local.get $l4
                  i32.load offset=776
                  i32.const 0
                  i32.ne
                  i32.or
                  local.tee $p2
                  local.get $p0
                  i32.eqz
                  i32.or
                  i32.eqz
                  if $I25
                    local.get $l4
                    local.get $p1
                    i64.load offset=24 align=1
                    i64.store offset=448
                    local.get $l4
                    local.get $p1
                    i64.load offset=16 align=1
                    i64.store offset=440
                    local.get $l4
                    local.get $p1
                    i64.load offset=8 align=1
                    i64.store offset=432
                    local.get $l4
                    local.get $p1
                    i64.load align=1
                    i64.store offset=424
                    local.get $l4
                    local.get $p3
                    i64.load offset=8 align=1
                    i64.store offset=400
                    local.get $l4
                    local.get $p3
                    i64.load offset=16 align=1
                    i64.store offset=408
                    local.get $l4
                    local.get $p3
                    i64.load offset=24 align=1
                    i64.store offset=416
                    local.get $l4
                    local.get $p3
                    i64.load align=1
                    i64.store offset=392
                    global.get $__stack_pointer
                    i32.const 48
                    i32.sub
                    local.tee $p2
                    global.set $__stack_pointer
                    call $prlrt::burn_gas_function_call__
                    local.get $p2
                    i32.const 40
                    i32.add
                    global.get $__memory_base
                    local.tee $l8
                    i32.const 162
                    i32.add
                    call $prlrt::__prlt_string::__prlt_string_char_const*_
                    local.set $l9
                    local.get $p2
                    i32.const 32
                    i32.add
                    local.get $l8
                    i32.const 254
                    i32.add
                    call $prlrt::__prlt_string::__prlt_string_char_const*_
                    local.set $l11
                    local.get $l4
                    i32.const 392
                    i32.add
                    local.set $p3
                    global.get $__stack_pointer
                    i32.const 160
                    i32.sub
                    local.tee $p1
                    global.set $__stack_pointer
                    global.get $__memory_base
                    local.tee $l7
                    i32.const 2004
                    i32.add
                    i32.load
                    i64.load16_u offset=14
                    i64.const 2
                    i64.shl
                    call $prlrt::burn_gas_unsigned_long_long_
                    local.get $l7
                    i32.const 713
                    i32.add
                    local.get $l4
                    i32.const 424
                    i32.add
                    local.tee $l10
                    local.tee $l6
                    local.get $p1
                    i32.const 96
                    i32.add
                    call $prlrt::LongIntInternal<256>::LongIntInternal__
                    local.tee $l5
                    call $GCLLongInt_Sub_256
                    local.get $l7
                    i32.const 745
                    i32.add
                    local.get $l6
                    local.get $p1
                    i32.const -64
                    i32.sub
                    call $prlrt::LongIntInternal<256>::LongIntInternal__
                    local.tee $l7
                    call $GCLLongInt_Sub_256
                    block $B26
                      block $B27
                        local.get $l6
                        call $GCLLongInt_IsSign_256
                        i32.eqz
                        if $I28
                          local.get $p1
                          local.get $l5
                          i64.load offset=24 align=1
                          i64.store offset=152
                          local.get $p1
                          local.get $l5
                          i64.load offset=16 align=1
                          i64.store offset=144
                          local.get $p1
                          local.get $l5
                          i64.load offset=8 align=1
                          i64.store offset=136
                          local.get $p1
                          local.get $l5
                          i64.load align=1
                          i64.store offset=128
                          local.get $p1
                          i32.const 32
                          i32.add
                          call $prlrt::LongIntInternal<256>::LongIntInternal__
                          local.tee $l5
                          local.get $p1
                          i64.load offset=152
                          i64.store offset=24 align=1
                          local.get $l5
                          local.get $p1
                          i64.load offset=144
                          i64.store offset=16 align=1
                          local.get $l5
                          local.get $p1
                          i64.load offset=136
                          i64.store offset=8 align=1
                          local.get $l5
                          local.get $p1
                          i64.load offset=128
                          i64.store align=1
                          local.get $l5
                          local.get $p3
                          call $prlrt::____longint<_short_256>::lt_prlrt::____longint<_short_256>_const&__const
                          br_if $B27
                        end
                        local.get $l6
                        call $GCLLongInt_IsSign_256
                        i32.eqz
                        br_if $B26
                        local.get $p1
                        local.get $l7
                        i64.load offset=24 align=1
                        i64.store offset=152
                        local.get $p1
                        local.get $l7
                        i64.load offset=16 align=1
                        i64.store offset=144
                        local.get $p1
                        local.get $l7
                        i64.load offset=8 align=1
                        i64.store offset=136
                        local.get $p1
                        local.get $l7
                        i64.load align=1
                        i64.store offset=128
                        local.get $p1
                        call $prlrt::LongIntInternal<256>::LongIntInternal__
                        local.tee $l5
                        local.get $p1
                        i64.load offset=152
                        i64.store offset=24 align=1
                        local.get $l5
                        local.get $p1
                        i64.load offset=144
                        i64.store offset=16 align=1
                        local.get $l5
                        local.get $p1
                        i64.load offset=136
                        i64.store offset=8 align=1
                        local.get $l5
                        local.get $p1
                        i64.load offset=128
                        i64.store align=1
                        local.get $l5
                        local.get $p3
                        call $prlrt::____longint<_short_256>::gt_prlrt::____longint<_short_256>_const&__const
                        i32.eqz
                        br_if $B26
                      end
                      local.get $p1
                      i32.const 128
                      i32.add
                      local.tee $l5
                      global.get $__memory_base
                      local.tee $l7
                      i32.const 208
                      i32.add
                      local.get $p1
                      i32.const 32
                      i32.add
                      local.get $l7
                      i32.const 154
                      i32.add
                      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
                      local.tee $l7
                      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_std::__2::operator+<char__std::__2::char_traits<char>__std::__2::allocator<char>>_char_const*__std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>&&_
                      local.get $l5
                      i32.const 1
                      call $prlrt::gcl_exception::throw_exception_std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_const&__prlrt::ExceptionType_
                      local.get $l5
                      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                      local.get $l7
                      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                    end
                    local.get $l6
                    local.get $p3
                    local.get $p1
                    i32.const 32
                    i32.add
                    call $prlrt::LongIntInternal<256>::LongIntInternal__
                    local.tee $l6
                    call $GCLLongInt_Add_256
                    local.get $p1
                    local.get $l6
                    i64.load offset=24 align=1
                    i64.store offset=152
                    local.get $p1
                    local.get $l6
                    i64.load offset=16 align=1
                    i64.store offset=144
                    local.get $p1
                    local.get $l6
                    i64.load offset=8 align=1
                    i64.store offset=136
                    local.get $p1
                    local.get $l6
                    i64.load align=1
                    i64.store offset=128
                    local.get $p2
                    call $prlrt::LongIntInternal<256>::LongIntInternal__
                    local.tee $l6
                    local.get $p1
                    i64.load offset=152
                    i64.store offset=24 align=1
                    local.get $l6
                    local.get $p1
                    i64.load offset=144
                    i64.store offset=16 align=1
                    local.get $l6
                    local.get $p1
                    i64.load offset=136
                    i64.store offset=8 align=1
                    local.get $l6
                    local.get $p1
                    i64.load offset=128
                    i64.store align=1
                    local.get $p1
                    i32.const 160
                    i32.add
                    global.set $__stack_pointer
                    i32.const 38
                    local.get $l8
                    i32.const 127
                    i32.add
                    local.tee $p1
                    local.get $l10
                    local.get $l8
                    i32.const 92
                    i32.add
                    local.tee $l6
                    local.get $l9
                    local.get $p1
                    local.get $p3
                    local.get $l6
                    local.get $l11
                    local.get $p1
                    local.get $p2
                    call $void_prlrt::__prlt___debug::__prli_print<prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>>_unsigned_int__char_const*__prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&&__const
                    local.get $l11
                    call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                    drop
                    local.get $l9
                    call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                    drop
                    local.get $p2
                    i32.const 48
                    i32.add
                    global.set $__stack_pointer
                    i32.const 0
                    local.set $p2
                  end
                  i32.const 2
                  i32.const 0
                  local.get $p2
                  select
                  local.set $p3
                  local.get $p0
                  i32.eqz
                  br_if $B5
                  local.get $p2
                  i32.eqz
                  br_if $B7
                  br $B5
                end
                local.get $l4
                i32.const 744
                i32.add
                call $prlrt::LongIntInternal<256>::LongIntInternal__
                local.tee $p1
                local.get $l4
                i32.const 780
                i32.add
                local.get $l4
                i32.const 776
                i32.add
                call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                i32.eqz
                br_if $B6
                local.get $l4
                i32.const 712
                i32.add
                call $prlrt::LongIntInternal<256>::LongIntInternal__
                local.tee $p3
                local.get $l4
                i32.const 780
                i32.add
                local.get $l4
                i32.const 776
                i32.add
                call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
                i32.const 1
                i32.xor
                local.get $l4
                i32.load offset=776
                i32.const 0
                i32.ne
                i32.or
                local.tee $p2
                local.get $p0
                i32.eqz
                i32.or
                i32.eqz
                if $I29
                  local.get $l4
                  local.get $p1
                  i64.load offset=24 align=1
                  i64.store offset=512
                  local.get $l4
                  local.get $p1
                  i64.load offset=16 align=1
                  i64.store offset=504
                  local.get $l4
                  local.get $p1
                  i64.load offset=8 align=1
                  i64.store offset=496
                  local.get $l4
                  local.get $p1
                  i64.load align=1
                  i64.store offset=488
                  local.get $l4
                  local.get $p3
                  i64.load offset=8 align=1
                  i64.store offset=464
                  local.get $l4
                  local.get $p3
                  i64.load offset=16 align=1
                  i64.store offset=472
                  local.get $l4
                  local.get $p3
                  i64.load offset=24 align=1
                  i64.store offset=480
                  local.get $l4
                  local.get $p3
                  i64.load align=1
                  i64.store offset=456
                  global.get $__stack_pointer
                  i32.const 48
                  i32.sub
                  local.tee $p2
                  global.set $__stack_pointer
                  call $prlrt::burn_gas_function_call__
                  local.get $p2
                  i32.const 40
                  i32.add
                  global.get $__memory_base
                  local.tee $l8
                  i32.const 152
                  i32.add
                  call $prlrt::__prlt_string::__prlt_string_char_const*_
                  local.set $l9
                  local.get $p2
                  i32.const 32
                  i32.add
                  local.get $l8
                  i32.const 254
                  i32.add
                  call $prlrt::__prlt_string::__prlt_string_char_const*_
                  local.set $l11
                  local.get $l4
                  i32.const 488
                  i32.add
                  local.set $p3
                  global.get $__stack_pointer
                  i32.const 160
                  i32.sub
                  local.tee $p1
                  global.set $__stack_pointer
                  global.get $__memory_base
                  local.tee $l7
                  i32.const 2004
                  i32.add
                  i32.load
                  i64.load16_u offset=14
                  i64.const 2
                  i64.shl
                  call $prlrt::burn_gas_unsigned_long_long_
                  local.get $l7
                  i32.const 745
                  i32.add
                  local.get $l4
                  i32.const 456
                  i32.add
                  local.tee $l10
                  local.tee $l6
                  local.get $p1
                  i32.const 96
                  i32.add
                  call $prlrt::LongIntInternal<256>::LongIntInternal__
                  local.tee $l5
                  call $GCLLongInt_Add_256
                  local.get $l7
                  i32.const 713
                  i32.add
                  local.get $l6
                  local.get $p1
                  i32.const -64
                  i32.sub
                  call $prlrt::LongIntInternal<256>::LongIntInternal__
                  local.tee $l7
                  call $GCLLongInt_Add_256
                  block $B30
                    block $B31
                      local.get $l6
                      call $GCLLongInt_IsSign_256
                      i32.eqz
                      if $I32
                        local.get $p1
                        local.get $l5
                        i64.load offset=24 align=1
                        i64.store offset=152
                        local.get $p1
                        local.get $l5
                        i64.load offset=16 align=1
                        i64.store offset=144
                        local.get $p1
                        local.get $l5
                        i64.load offset=8 align=1
                        i64.store offset=136
                        local.get $p1
                        local.get $l5
                        i64.load align=1
                        i64.store offset=128
                        local.get $p1
                        i32.const 32
                        i32.add
                        call $prlrt::LongIntInternal<256>::LongIntInternal__
                        local.tee $l5
                        local.get $p1
                        i64.load offset=152
                        i64.store offset=24 align=1
                        local.get $l5
                        local.get $p1
                        i64.load offset=144
                        i64.store offset=16 align=1
                        local.get $l5
                        local.get $p1
                        i64.load offset=136
                        i64.store offset=8 align=1
                        local.get $l5
                        local.get $p1
                        i64.load offset=128
                        i64.store align=1
                        local.get $p3
                        local.get $l5
                        call $prlrt::____longint<_short_256>::lt_prlrt::____longint<_short_256>_const&__const
                        br_if $B31
                      end
                      local.get $l6
                      call $GCLLongInt_IsSign_256
                      i32.eqz
                      br_if $B30
                      local.get $p1
                      local.get $l7
                      i64.load offset=24 align=1
                      i64.store offset=152
                      local.get $p1
                      local.get $l7
                      i64.load offset=16 align=1
                      i64.store offset=144
                      local.get $p1
                      local.get $l7
                      i64.load offset=8 align=1
                      i64.store offset=136
                      local.get $p1
                      local.get $l7
                      i64.load align=1
                      i64.store offset=128
                      local.get $p1
                      call $prlrt::LongIntInternal<256>::LongIntInternal__
                      local.tee $l5
                      local.get $p1
                      i64.load offset=152
                      i64.store offset=24 align=1
                      local.get $l5
                      local.get $p1
                      i64.load offset=144
                      i64.store offset=16 align=1
                      local.get $l5
                      local.get $p1
                      i64.load offset=136
                      i64.store offset=8 align=1
                      local.get $l5
                      local.get $p1
                      i64.load offset=128
                      i64.store align=1
                      local.get $p3
                      local.get $l5
                      call $prlrt::____longint<_short_256>::gt_prlrt::____longint<_short_256>_const&__const
                      i32.eqz
                      br_if $B30
                    end
                    local.get $p1
                    i32.const 128
                    i32.add
                    local.tee $l5
                    global.get $__memory_base
                    local.tee $l7
                    i32.const 221
                    i32.add
                    local.get $p1
                    i32.const 32
                    i32.add
                    local.get $l7
                    i32.const 144
                    i32.add
                    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
                    local.tee $l7
                    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_std::__2::operator+<char__std::__2::char_traits<char>__std::__2::allocator<char>>_char_const*__std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>&&_
                    local.get $l5
                    i32.const 2
                    call $prlrt::gcl_exception::throw_exception_std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_const&__prlrt::ExceptionType_
                    local.get $l5
                    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                    local.get $l7
                    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                  end
                  local.get $p3
                  local.get $l6
                  local.get $p1
                  i32.const 32
                  i32.add
                  call $prlrt::LongIntInternal<256>::LongIntInternal__
                  local.tee $l6
                  call $GCLLongInt_Sub_256
                  local.get $p1
                  local.get $l6
                  i64.load offset=24 align=1
                  i64.store offset=152
                  local.get $p1
                  local.get $l6
                  i64.load offset=16 align=1
                  i64.store offset=144
                  local.get $p1
                  local.get $l6
                  i64.load offset=8 align=1
                  i64.store offset=136
                  local.get $p1
                  local.get $l6
                  i64.load align=1
                  i64.store offset=128
                  local.get $p2
                  call $prlrt::LongIntInternal<256>::LongIntInternal__
                  local.tee $l6
                  local.get $p1
                  i64.load offset=152
                  i64.store offset=24 align=1
                  local.get $l6
                  local.get $p1
                  i64.load offset=144
                  i64.store offset=16 align=1
                  local.get $l6
                  local.get $p1
                  i64.load offset=136
                  i64.store offset=8 align=1
                  local.get $l6
                  local.get $p1
                  i64.load offset=128
                  i64.store align=1
                  local.get $p1
                  i32.const 160
                  i32.add
                  global.set $__stack_pointer
                  i32.const 42
                  local.get $l8
                  i32.const 127
                  i32.add
                  local.tee $p1
                  local.get $p3
                  local.get $l8
                  i32.const 92
                  i32.add
                  local.tee $p3
                  local.get $l9
                  local.get $p1
                  local.get $l10
                  local.get $p3
                  local.get $l11
                  local.get $p1
                  local.get $p2
                  call $void_prlrt::__prlt___debug::__prli_print<prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>>_unsigned_int__char_const*__prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&&__const
                  local.get $l11
                  call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                  drop
                  local.get $l9
                  call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                  drop
                  local.get $p2
                  i32.const 48
                  i32.add
                  global.set $__stack_pointer
                  i32.const 0
                  local.set $p2
                end
                i32.const 2
                i32.const 0
                local.get $p2
                select
                local.set $p3
                local.get $p0
                i32.eqz
                br_if $B5
                local.get $p2
                i32.eqz
                br_if $B7
                br $B5
              end
              local.get $l4
              i32.const 744
              i32.add
              call $prlrt::LongIntInternal<256>::LongIntInternal__
              local.tee $p1
              local.get $l4
              i32.const 780
              i32.add
              local.get $l4
              i32.const 776
              i32.add
              call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
              i32.eqz
              br_if $B6
              local.get $l4
              i32.const 712
              i32.add
              call $prlrt::LongIntInternal<256>::LongIntInternal__
              local.tee $p3
              local.get $l4
              i32.const 780
              i32.add
              local.get $l4
              i32.const 776
              i32.add
              call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
              i32.const 1
              i32.xor
              local.get $l4
              i32.load offset=776
              i32.const 0
              i32.ne
              i32.or
              local.tee $p2
              local.get $p0
              i32.eqz
              i32.or
              i32.eqz
              if $I33
                local.get $l4
                local.get $p1
                i64.load offset=24 align=1
                i64.store offset=576
                local.get $l4
                local.get $p1
                i64.load offset=16 align=1
                i64.store offset=568
                local.get $l4
                local.get $p1
                i64.load offset=8 align=1
                i64.store offset=560
                local.get $l4
                local.get $p1
                i64.load align=1
                i64.store offset=552
                local.get $l4
                local.get $p3
                i64.load offset=8 align=1
                i64.store offset=528
                local.get $l4
                local.get $p3
                i64.load offset=16 align=1
                i64.store offset=536
                local.get $l4
                local.get $p3
                i64.load offset=24 align=1
                i64.store offset=544
                local.get $l4
                local.get $p3
                i64.load align=1
                i64.store offset=520
                global.get $__stack_pointer
                i32.const 48
                i32.sub
                local.tee $l7
                global.set $__stack_pointer
                call $prlrt::burn_gas_function_call__
                local.get $l7
                i32.const 40
                i32.add
                global.get $__memory_base
                local.tee $l8
                i32.const 172
                i32.add
                call $prlrt::__prlt_string::__prlt_string_char_const*_
                local.set $l9
                local.get $l7
                i32.const 32
                i32.add
                local.get $l8
                i32.const 254
                i32.add
                call $prlrt::__prlt_string::__prlt_string_char_const*_
                local.set $l11
                global.get $__stack_pointer
                i32.const 128
                i32.sub
                local.tee $p1
                global.set $__stack_pointer
                global.get $__memory_base
                local.tee $p3
                i32.const 2004
                i32.add
                i32.load
                i64.load16_u offset=16
                i64.const 2
                i64.shl
                call $prlrt::burn_gas_unsigned_long_long_
                local.get $p3
                i32.const 713
                i32.add
                local.get $l4
                i32.const 520
                i32.add
                local.tee $l6
                local.get $p1
                i32.const -64
                i32.sub
                call $prlrt::LongIntInternal<256>::LongIntInternal__
                local.tee $p2
                call $GCLLongInt_Div_256
                local.get $p3
                i32.const 745
                i32.add
                local.get $l6
                local.get $p1
                i32.const 32
                i32.add
                call $prlrt::LongIntInternal<256>::LongIntInternal__
                local.tee $p3
                call $GCLLongInt_Div_256
                local.get $l4
                i32.const 552
                i32.add
                local.tee $l5
                call $GCLLongInt_IsSign_256
                local.set $l12
                local.get $l6
                call $GCLLongInt_IsSign_256
                local.set $l10
                block $B34
                  local.get $l12
                  i32.eqz
                  if $I35
                    local.get $l10
                    i32.eqz
                    if $I36
                      local.get $p1
                      local.get $p2
                      i64.load offset=24 align=1
                      i64.store offset=120
                      local.get $p1
                      local.get $p2
                      i64.load offset=16 align=1
                      i64.store offset=112
                      local.get $p1
                      local.get $p2
                      i64.load offset=8 align=1
                      i64.store offset=104
                      local.get $p1
                      local.get $p2
                      i64.load align=1
                      i64.store offset=96
                      local.get $p1
                      call $prlrt::LongIntInternal<256>::LongIntInternal__
                      local.tee $p2
                      local.get $p1
                      i64.load offset=120
                      i64.store offset=24 align=1
                      local.get $p2
                      local.get $p1
                      i64.load offset=112
                      i64.store offset=16 align=1
                      local.get $p2
                      local.get $p1
                      i64.load offset=104
                      i64.store offset=8 align=1
                      local.get $p2
                      local.get $p1
                      i64.load offset=96
                      i64.store align=1
                      local.get $p2
                      local.get $l5
                      call $prlrt::____longint<_short_256>::lt_prlrt::____longint<_short_256>_const&__const
                      i32.eqz
                      br_if $B34
                      local.get $p1
                      i32.const 96
                      i32.add
                      local.tee $p2
                      global.get $__memory_base
                      local.tee $p3
                      i32.const 208
                      i32.add
                      local.get $p1
                      local.get $p3
                      i32.const 164
                      i32.add
                      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
                      local.tee $p3
                      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_std::__2::operator+<char__std::__2::char_traits<char>__std::__2::allocator<char>>_char_const*__std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>&&_
                      local.get $p2
                      i32.const 1
                      call $prlrt::gcl_exception::throw_exception_std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_const&__prlrt::ExceptionType_
                      local.get $p2
                      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                      local.get $p3
                      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                      br $B34
                    end
                    local.get $l6
                    call $GCLLongInt_IsSign_256
                    i32.eqz
                    br_if $B34
                    local.get $p1
                    local.get $p3
                    i64.load offset=24 align=1
                    i64.store offset=120
                    local.get $p1
                    local.get $p3
                    i64.load offset=16 align=1
                    i64.store offset=112
                    local.get $p1
                    local.get $p3
                    i64.load offset=8 align=1
                    i64.store offset=104
                    local.get $p1
                    local.get $p3
                    i64.load align=1
                    i64.store offset=96
                    local.get $p1
                    call $prlrt::LongIntInternal<256>::LongIntInternal__
                    local.tee $p2
                    local.get $p1
                    i64.load offset=120
                    i64.store offset=24 align=1
                    local.get $p2
                    local.get $p1
                    i64.load offset=112
                    i64.store offset=16 align=1
                    local.get $p2
                    local.get $p1
                    i64.load offset=104
                    i64.store offset=8 align=1
                    local.get $p2
                    local.get $p1
                    i64.load offset=96
                    i64.store align=1
                    local.get $p2
                    local.get $l5
                    call $prlrt::____longint<_short_256>::lt_prlrt::____longint<_short_256>_const&__const
                    i32.eqz
                    br_if $B34
                    local.get $p1
                    i32.const 96
                    i32.add
                    local.tee $p2
                    global.get $__memory_base
                    local.tee $p3
                    i32.const 221
                    i32.add
                    local.get $p1
                    local.get $p3
                    i32.const 164
                    i32.add
                    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
                    local.tee $p3
                    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_std::__2::operator+<char__std::__2::char_traits<char>__std::__2::allocator<char>>_char_const*__std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>&&_
                    local.get $p2
                    i32.const 2
                    call $prlrt::gcl_exception::throw_exception_std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_const&__prlrt::ExceptionType_
                    local.get $p2
                    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                    local.get $p3
                    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                    br $B34
                  end
                  local.get $l10
                  i32.eqz
                  if $I37
                    local.get $p1
                    local.get $p3
                    i64.load offset=24 align=1
                    i64.store offset=120
                    local.get $p1
                    local.get $p3
                    i64.load offset=16 align=1
                    i64.store offset=112
                    local.get $p1
                    local.get $p3
                    i64.load offset=8 align=1
                    i64.store offset=104
                    local.get $p1
                    local.get $p3
                    i64.load align=1
                    i64.store offset=96
                    local.get $p1
                    call $prlrt::LongIntInternal<256>::LongIntInternal__
                    local.tee $p2
                    local.get $p1
                    i64.load offset=120
                    i64.store offset=24 align=1
                    local.get $p2
                    local.get $p1
                    i64.load offset=112
                    i64.store offset=16 align=1
                    local.get $p2
                    local.get $p1
                    i64.load offset=104
                    i64.store offset=8 align=1
                    local.get $p2
                    local.get $p1
                    i64.load offset=96
                    i64.store align=1
                    local.get $p2
                    local.get $l5
                    call $prlrt::____longint<_short_256>::gt_prlrt::____longint<_short_256>_const&__const
                    i32.eqz
                    br_if $B34
                    local.get $p1
                    i32.const 96
                    i32.add
                    local.tee $p2
                    global.get $__memory_base
                    local.tee $p3
                    i32.const 221
                    i32.add
                    local.get $p1
                    local.get $p3
                    i32.const 164
                    i32.add
                    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
                    local.tee $p3
                    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_std::__2::operator+<char__std::__2::char_traits<char>__std::__2::allocator<char>>_char_const*__std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>&&_
                    local.get $p2
                    i32.const 2
                    call $prlrt::gcl_exception::throw_exception_std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_const&__prlrt::ExceptionType_
                    local.get $p2
                    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                    local.get $p3
                    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                    br $B34
                  end
                  local.get $l6
                  call $GCLLongInt_IsSign_256
                  i32.eqz
                  br_if $B34
                  local.get $p1
                  local.get $p2
                  i64.load offset=24 align=1
                  i64.store offset=120
                  local.get $p1
                  local.get $p2
                  i64.load offset=16 align=1
                  i64.store offset=112
                  local.get $p1
                  local.get $p2
                  i64.load offset=8 align=1
                  i64.store offset=104
                  local.get $p1
                  local.get $p2
                  i64.load align=1
                  i64.store offset=96
                  local.get $p1
                  call $prlrt::LongIntInternal<256>::LongIntInternal__
                  local.tee $p2
                  local.get $p1
                  i64.load offset=120
                  i64.store offset=24 align=1
                  local.get $p2
                  local.get $p1
                  i64.load offset=112
                  i64.store offset=16 align=1
                  local.get $p2
                  local.get $p1
                  i64.load offset=104
                  i64.store offset=8 align=1
                  local.get $p2
                  local.get $p1
                  i64.load offset=96
                  i64.store align=1
                  local.get $p2
                  local.get $l5
                  call $prlrt::____longint<_short_256>::gt_prlrt::____longint<_short_256>_const&__const
                  i32.eqz
                  br_if $B34
                  local.get $p1
                  i32.const 96
                  i32.add
                  local.tee $p2
                  global.get $__memory_base
                  local.tee $p3
                  i32.const 208
                  i32.add
                  local.get $p1
                  local.get $p3
                  i32.const 164
                  i32.add
                  call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
                  local.tee $p3
                  call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_std::__2::operator+<char__std::__2::char_traits<char>__std::__2::allocator<char>>_char_const*__std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>&&_
                  local.get $p2
                  i32.const 1
                  call $prlrt::gcl_exception::throw_exception_std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_const&__prlrt::ExceptionType_
                  local.get $p2
                  call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                  local.get $p3
                  call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                end
                local.get $l5
                local.get $l6
                local.get $p1
                call $prlrt::LongIntInternal<256>::LongIntInternal__
                local.tee $p2
                call $GCLLongInt_Mul_256
                local.get $p1
                local.get $p2
                i64.load offset=24 align=1
                i64.store offset=120
                local.get $p1
                local.get $p2
                i64.load offset=16 align=1
                i64.store offset=112
                local.get $p1
                local.get $p2
                i64.load offset=8 align=1
                i64.store offset=104
                local.get $p1
                local.get $p2
                i64.load align=1
                i64.store offset=96
                local.get $l7
                call $prlrt::LongIntInternal<256>::LongIntInternal__
                local.tee $p2
                local.get $p1
                i64.load offset=120
                i64.store offset=24 align=1
                local.get $p2
                local.get $p1
                i64.load offset=112
                i64.store offset=16 align=1
                local.get $p2
                local.get $p1
                i64.load offset=104
                i64.store offset=8 align=1
                local.get $p2
                local.get $p1
                i64.load offset=96
                i64.store align=1
                local.get $p1
                i32.const 128
                i32.add
                global.set $__stack_pointer
                i32.const 46
                local.get $l8
                i32.const 127
                i32.add
                local.tee $p1
                local.get $l5
                local.get $l8
                i32.const 92
                i32.add
                local.tee $p2
                local.get $l9
                local.get $p1
                local.get $l6
                local.get $p2
                local.get $l11
                local.get $p1
                local.get $l7
                call $void_prlrt::__prlt___debug::__prli_print<prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>>_unsigned_int__char_const*__prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&&__const
                local.get $l11
                call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                drop
                local.get $l9
                call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
                drop
                local.get $l7
                i32.const 48
                i32.add
                global.set $__stack_pointer
                i32.const 0
                local.set $p2
              end
              i32.const 2
              i32.const 0
              local.get $p2
              select
              local.set $p3
              local.get $p0
              i32.eqz
              br_if $B5
              local.get $p2
              i32.eqz
              br_if $B7
              br $B5
            end
            local.get $l4
            i32.const 744
            i32.add
            call $prlrt::LongIntInternal<256>::LongIntInternal__
            local.tee $p1
            local.get $l4
            i32.const 780
            i32.add
            local.get $l4
            i32.const 776
            i32.add
            call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
            i32.eqz
            br_if $B6
            local.get $l4
            i32.const 712
            i32.add
            call $prlrt::LongIntInternal<256>::LongIntInternal__
            local.tee $p3
            local.get $l4
            i32.const 780
            i32.add
            local.get $l4
            i32.const 776
            i32.add
            call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
            i32.const 1
            i32.xor
            local.get $l4
            i32.load offset=776
            i32.const 0
            i32.ne
            i32.or
            local.tee $p2
            local.get $p0
            i32.eqz
            i32.or
            i32.eqz
            if $I38
              local.get $l4
              local.get $p1
              i64.load offset=24 align=1
              i64.store offset=640
              local.get $l4
              local.get $p1
              i64.load offset=16 align=1
              i64.store offset=632
              local.get $l4
              local.get $p1
              i64.load offset=8 align=1
              i64.store offset=624
              local.get $l4
              local.get $p1
              i64.load align=1
              i64.store offset=616
              local.get $l4
              local.get $p3
              i64.load offset=8 align=1
              i64.store offset=592
              local.get $l4
              local.get $p3
              i64.load offset=16 align=1
              i64.store offset=600
              local.get $l4
              local.get $p3
              i64.load offset=24 align=1
              i64.store offset=608
              local.get $l4
              local.get $p3
              i64.load align=1
              i64.store offset=584
              global.get $__stack_pointer
              i32.const 48
              i32.sub
              local.tee $p2
              global.set $__stack_pointer
              call $prlrt::burn_gas_function_call__
              local.get $p2
              i32.const 40
              i32.add
              global.get $__memory_base
              local.tee $l6
              i32.const 142
              i32.add
              call $prlrt::__prlt_string::__prlt_string_char_const*_
              local.set $l7
              local.get $p2
              i32.const 32
              i32.add
              local.get $l6
              i32.const 254
              i32.add
              call $prlrt::__prlt_string::__prlt_string_char_const*_
              local.set $l8
              local.get $l4
              i32.const 616
              i32.add
              local.tee $l11
              local.set $p3
              global.get $__stack_pointer
              i32.const -64
              i32.add
              local.tee $p1
              global.set $__stack_pointer
              global.get $__memory_base
              i32.const 2004
              i32.add
              i32.load
              i64.load16_u offset=16
              i64.const 2
              i64.shl
              call $prlrt::burn_gas_unsigned_long_long_
              local.get $l4
              i32.const 584
              i32.add
              local.tee $l5
              call $prlrt::____longint<_short_256>::isZero___const
              if $I39
                local.get $p1
                i32.const 32
                i32.add
                local.tee $l9
                global.get $__memory_base
                local.tee $l10
                i32.const 235
                i32.add
                local.get $p1
                local.get $l10
                i32.const 134
                i32.add
                call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
                local.tee $l10
                call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_std::__2::operator+<char__std::__2::char_traits<char>__std::__2::allocator<char>>_char_const*__std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>&&_
                local.get $l9
                i32.const 3
                call $prlrt::gcl_exception::throw_exception_std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_const&__prlrt::ExceptionType_
                local.get $l9
                call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                local.get $l10
                call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
              end
              block $B40
                local.get $l5
                call $GCLLongInt_IsSign_256
                i32.eqz
                br_if $B40
                local.get $p3
                call $prlrt::____longint<_short_256>::isMinValue___const
                i32.eqz
                br_if $B40
                local.get $p1
                i32.const 32
                i32.add
                local.tee $l9
                global.get $__memory_base
                local.tee $l10
                i32.const 208
                i32.add
                local.get $p1
                local.get $l10
                i32.const 134
                i32.add
                call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
                local.tee $l10
                call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_std::__2::operator+<char__std::__2::char_traits<char>__std::__2::allocator<char>>_char_const*__std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>&&_
                local.get $l9
                i32.const 1
                call $prlrt::gcl_exception::throw_exception_std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_const&__prlrt::ExceptionType_
                local.get $l9
                call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
                local.get $l10
                call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
              end
              local.get $p3
              local.get $l5
              local.get $p1
              call $prlrt::LongIntInternal<256>::LongIntInternal__
              local.tee $p3
              call $GCLLongInt_Div_256
              local.get $p1
              local.get $p3
              i64.load offset=24 align=1
              i64.store offset=56
              local.get $p1
              local.get $p3
              i64.load offset=16 align=1
              i64.store offset=48
              local.get $p1
              local.get $p3
              i64.load offset=8 align=1
              i64.store offset=40
              local.get $p1
              local.get $p3
              i64.load align=1
              i64.store offset=32
              local.get $p2
              call $prlrt::LongIntInternal<256>::LongIntInternal__
              local.tee $p3
              local.get $p1
              i64.load offset=56
              i64.store offset=24 align=1
              local.get $p3
              local.get $p1
              i64.load offset=48
              i64.store offset=16 align=1
              local.get $p3
              local.get $p1
              i64.load offset=40
              i64.store offset=8 align=1
              local.get $p3
              local.get $p1
              i64.load offset=32
              i64.store align=1
              local.get $p1
              i32.const -64
              i32.sub
              global.set $__stack_pointer
              i32.const 50
              local.get $l6
              i32.const 127
              i32.add
              local.tee $p1
              local.get $l11
              local.get $l6
              i32.const 92
              i32.add
              local.tee $p3
              local.get $l7
              local.get $p1
              local.get $l5
              local.get $p3
              local.get $l8
              local.get $p1
              local.get $p2
              call $void_prlrt::__prlt___debug::__prli_print<prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>>_unsigned_int__char_const*__prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&&__const
              local.get $l8
              call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
              drop
              local.get $l7
              call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
              drop
              local.get $p2
              i32.const 48
              i32.add
              global.set $__stack_pointer
              i32.const 0
              local.set $p2
            end
            i32.const 2
            i32.const 0
            local.get $p2
            select
            local.set $p3
            local.get $p0
            i32.eqz
            br_if $B5
            local.get $p2
            i32.eqz
            br_if $B7
            br $B5
          end
          local.get $l4
          i32.const 744
          i32.add
          call $prlrt::LongIntInternal<256>::LongIntInternal__
          local.tee $p1
          local.get $l4
          i32.const 780
          i32.add
          local.get $l4
          i32.const 776
          i32.add
          call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
          i32.eqz
          br_if $B6
          local.get $l4
          i32.const 712
          i32.add
          call $prlrt::LongIntInternal<256>::LongIntInternal__
          local.tee $p3
          local.get $l4
          i32.const 780
          i32.add
          local.get $l4
          i32.const 776
          i32.add
          call $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_
          i32.const 1
          i32.xor
          local.get $l4
          i32.load offset=776
          i32.const 0
          i32.ne
          i32.or
          local.tee $p2
          local.get $p0
          i32.eqz
          i32.or
          i32.eqz
          if $I41
            local.get $l4
            local.get $p1
            i64.load offset=24 align=1
            i64.store offset=704
            local.get $l4
            local.get $p1
            i64.load offset=16 align=1
            i64.store offset=696
            local.get $l4
            local.get $p1
            i64.load offset=8 align=1
            i64.store offset=688
            local.get $l4
            local.get $p1
            i64.load align=1
            i64.store offset=680
            local.get $l4
            local.get $p3
            i64.load offset=8 align=1
            i64.store offset=656
            local.get $l4
            local.get $p3
            i64.load offset=16 align=1
            i64.store offset=664
            local.get $l4
            local.get $p3
            i64.load offset=24 align=1
            i64.store offset=672
            local.get $l4
            local.get $p3
            i64.load align=1
            i64.store offset=648
            global.get $__stack_pointer
            i32.const 48
            i32.sub
            local.tee $p2
            global.set $__stack_pointer
            call $prlrt::burn_gas_function_call__
            local.get $p2
            i32.const 40
            i32.add
            global.get $__memory_base
            local.tee $l6
            i32.const 182
            i32.add
            call $prlrt::__prlt_string::__prlt_string_char_const*_
            local.set $l7
            local.get $p2
            i32.const 32
            i32.add
            local.get $l6
            i32.const 254
            i32.add
            call $prlrt::__prlt_string::__prlt_string_char_const*_
            local.set $l8
            local.get $l4
            i32.const 680
            i32.add
            local.tee $l11
            local.set $p3
            global.get $__stack_pointer
            i32.const -64
            i32.add
            local.tee $p1
            global.set $__stack_pointer
            global.get $__memory_base
            i32.const 2004
            i32.add
            i32.load
            i64.load16_u offset=16
            i64.const 2
            i64.shl
            call $prlrt::burn_gas_unsigned_long_long_
            local.get $l4
            i32.const 648
            i32.add
            local.tee $l5
            call $prlrt::____longint<_short_256>::isZero___const
            if $I42
              local.get $p1
              i32.const 32
              i32.add
              local.tee $l9
              global.get $__memory_base
              local.tee $l10
              i32.const 235
              i32.add
              local.get $p1
              local.get $l10
              i32.const 174
              i32.add
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
              local.tee $l10
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_std::__2::operator+<char__std::__2::char_traits<char>__std::__2::allocator<char>>_char_const*__std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>&&_
              local.get $l9
              i32.const 3
              call $prlrt::gcl_exception::throw_exception_std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_const&__prlrt::ExceptionType_
              local.get $l9
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
              local.get $l10
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
            end
            block $B43
              local.get $l5
              call $GCLLongInt_IsSign_256
              i32.eqz
              br_if $B43
              local.get $p3
              call $prlrt::____longint<_short_256>::isMinValue___const
              i32.eqz
              br_if $B43
              local.get $p1
              i32.const 32
              i32.add
              local.tee $l9
              global.get $__memory_base
              local.tee $l10
              i32.const 208
              i32.add
              local.get $p1
              local.get $l10
              i32.const 174
              i32.add
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
              local.tee $l10
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_std::__2::operator+<char__std::__2::char_traits<char>__std::__2::allocator<char>>_char_const*__std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>&&_
              local.get $l9
              i32.const 1
              call $prlrt::gcl_exception::throw_exception_std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_const&__prlrt::ExceptionType_
              local.get $l9
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
              local.get $l10
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
            end
            local.get $p3
            local.get $l5
            local.get $p1
            call $prlrt::LongIntInternal<256>::LongIntInternal__
            local.tee $p3
            call $GCLLongInt_Mod_256
            local.get $p1
            local.get $p3
            i64.load offset=24 align=1
            i64.store offset=56
            local.get $p1
            local.get $p3
            i64.load offset=16 align=1
            i64.store offset=48
            local.get $p1
            local.get $p3
            i64.load offset=8 align=1
            i64.store offset=40
            local.get $p1
            local.get $p3
            i64.load align=1
            i64.store offset=32
            local.get $p2
            call $prlrt::LongIntInternal<256>::LongIntInternal__
            local.tee $p3
            local.get $p1
            i64.load offset=56
            i64.store offset=24 align=1
            local.get $p3
            local.get $p1
            i64.load offset=48
            i64.store offset=16 align=1
            local.get $p3
            local.get $p1
            i64.load offset=40
            i64.store offset=8 align=1
            local.get $p3
            local.get $p1
            i64.load offset=32
            i64.store align=1
            local.get $p1
            i32.const -64
            i32.sub
            global.set $__stack_pointer
            i32.const 54
            local.get $l6
            i32.const 127
            i32.add
            local.tee $p1
            local.get $l11
            local.get $l6
            i32.const 92
            i32.add
            local.tee $p3
            local.get $l7
            local.get $p1
            local.get $l5
            local.get $p3
            local.get $l8
            local.get $p1
            local.get $p2
            call $void_prlrt::__prlt___debug::__prli_print<prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>>_unsigned_int__char_const*__prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&&__const
            local.get $l8
            call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
            drop
            local.get $l7
            call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
            drop
            local.get $p2
            i32.const 48
            i32.add
            global.set $__stack_pointer
            i32.const 0
            local.set $p2
          end
          i32.const 2
          i32.const 0
          local.get $p2
          select
          local.set $p3
          local.get $p0
          i32.eqz
          local.get $p2
          i32.or
          br_if $B5
        end
        global.get $__stack_pointer
        i32.const 16
        i32.sub
        local.tee $p2
        global.set $__stack_pointer
        local.get $p0
        i32.load offset=12
        local.set $p0
        local.get $p2
        i32.const 0
        i32.store offset=12
        block $B44
          local.get $p2
          i32.load offset=12
          local.tee $p1
          local.get $p0
          i32.load offset=20
          local.tee $l6
          i32.ge_u
          if $I45
            local.get $p0
            i32.load offset=4
            local.get $p0
            i32.load
            local.tee $l5
            i32.sub
            i32.const 3
            i32.shr_s
            local.tee $p3
            local.get $p1
            local.get $l6
            i32.sub
            local.tee $p1
            i32.lt_u
            if $I46
              global.get $__stack_pointer
              i32.const 32
              i32.sub
              local.tee $l5
              global.set $__stack_pointer
              block $B47
                local.get $p1
                local.get $p3
                i32.sub
                local.tee $p3
                local.get $p0
                i32.load offset=8
                local.get $p0
                i32.load offset=4
                local.tee $l6
                i32.sub
                i32.const 3
                i32.shr_s
                i32.le_u
                if $I48
                  local.get $p0
                  i32.load offset=4
                  local.tee $p1
                  local.get $p3
                  i32.const 3
                  i32.shl
                  i32.add
                  local.set $p3
                  loop $L49
                    local.get $p1
                    local.get $p3
                    i32.eq
                    if $I50
                      local.get $p0
                      local.get $p3
                      i32.store offset=4
                    else
                      local.get $p1
                      call $prlrt::__prlt_token::__prlt_token__
                      i32.const 8
                      i32.add
                      local.set $p1
                      br $L49
                    end
                  end
                  br $B47
                end
                local.get $l5
                i32.const 8
                i32.add
                local.get $p0
                local.get $l6
                local.get $p0
                i32.load
                i32.sub
                i32.const 3
                i32.shr_s
                local.get $p3
                i32.add
                call $std::__2::vector<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>>::__recommend_unsigned_long__const
                local.get $p0
                i32.load offset=4
                local.get $p0
                i32.load
                i32.sub
                i32.const 3
                i32.shr_s
                local.get $p0
                i32.const 8
                i32.add
                call $std::__2::__split_buffer<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>&>::__split_buffer_unsigned_long__unsigned_long__std::__2::allocator<prlrt::__prlt_token>&_
                local.tee $l6
                i32.load offset=8
                local.tee $p1
                local.get $p3
                i32.const 3
                i32.shl
                i32.add
                local.set $p3
                loop $L51
                  local.get $p1
                  local.get $p3
                  i32.ne
                  if $I52
                    local.get $p1
                    call $prlrt::__prlt_token::__prlt_token__
                    i32.const 8
                    i32.add
                    local.set $p1
                    br $L51
                  end
                end
                local.get $l6
                local.get $p3
                i32.store offset=8
                local.get $p0
                local.get $l6
                call $std::__2::vector<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>>::__swap_out_circular_buffer_std::__2::__split_buffer<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>&>&_
                local.get $l6
                call $std::__2::__split_buffer<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>&>::~__split_buffer__
              end
              local.get $l5
              i32.const 32
              i32.add
              global.set $__stack_pointer
              br $B44
            end
            local.get $p1
            local.get $p3
            i32.lt_u
            if $I53
              local.get $p0
              local.get $l5
              local.get $p1
              i32.const 3
              i32.shl
              i32.add
              call $std::__2::vector<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>>::__base_destruct_at_end_prlrt::__prlt_token*_
            end
            br $B44
          end
          local.get $p0
          local.get $p1
          i32.store offset=20
        end
        local.get $p2
        i32.const 16
        i32.add
        global.set $__stack_pointer
        i32.const 0
        local.set $p3
        br $B5
      end
      i32.const 2
      local.set $p3
    end
    local.get $l4
    i32.const 784
    i32.add
    global.set $__stack_pointer
    local.get $p3)
  (func $prlrt::LongIntInternal<256>::LongIntInternal__ (type $t0) (param $p0 i32) (result i32)
    (local $l1 i32)
    local.get $p0
    i64.const 0
    i64.store align=1
    local.get $p0
    i64.const 0
    i64.store offset=24 align=1
    local.get $p0
    i64.const 0
    i64.store offset=16 align=1
    local.get $p0
    i64.const 0
    i64.store offset=8 align=1
    loop $L0 (result i32)
      local.get $l1
      i32.const 32
      i32.eq
      if $I1 (result i32)
        local.get $p0
      else
        local.get $p0
        local.get $l1
        i32.add
        i32.const 0
        i32.store8
        local.get $l1
        i32.const 1
        i32.add
        local.set $l1
        br $L0
      end
    end)
  (func $prlrt::____longint<_short_256>::map_from_serialized_data_unsigned_char_const*&__unsigned_int&__bool_ (type $t9) (param $p0 i32) (param $p1 i32) (param $p2 i32) (result i32)
    (local $l3 i32) (local $l4 i32)
    local.get $p2
    i32.load
    local.tee $l4
    i32.const 32
    i32.ge_u
    if $I0
      global.get $__memory_base
      i32.const 2004
      i32.add
      i32.load
      local.tee $l3
      i64.load16_u offset=74
      i64.const 5
      i64.shl
      local.get $l3
      i64.load16_u offset=72
      i64.add
      call $prlrt::burn_gas_unsigned_long_long_
      local.get $p0
      local.get $p1
      i32.load
      local.tee $l3
      i64.load align=1
      i64.store align=1
      local.get $p0
      local.get $l3
      i64.load offset=24 align=1
      i64.store offset=24 align=1
      local.get $p0
      local.get $l3
      i64.load offset=16 align=1
      i64.store offset=16 align=1
      local.get $p0
      local.get $l3
      i64.load offset=8 align=1
      i64.store offset=8 align=1
      local.get $p1
      local.get $p1
      i32.load
      i32.const 32
      i32.add
      i32.store
      local.get $p2
      local.get $p2
      i32.load
      i32.const 32
      i32.sub
      i32.store
    end
    local.get $l4
    i32.const 31
    i32.gt_u)
  (func $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__ (type $t0) (param $p0 i32) (result i32)
    (local $l1 i32) (local $l2 i32)
    local.get $p0
    i32.load offset=4
    local.tee $l1
    if $I0
      local.get $l1
      local.get $l1
      i32.load offset=4
      local.tee $l2
      i32.const 1
      i32.sub
      i32.store offset=4
      local.get $l2
      i32.eqz
      if $I1
        local.get $l1
        local.get $l1
        i32.load
        i32.load offset=8
        call_indirect $env.__indirect_function_table (type $t1)
        block $B2
          local.get $l1
          i32.const 8
          i32.add
          local.tee $l2
          i32.load
          if $I3
            local.get $l2
            call $long_std::__2::__libcpp_atomic_refcount_decrement<long>_long&_
            i32.const -1
            i32.ne
            br_if $B2
          end
          local.get $l1
          local.get $l1
          i32.load
          i32.load offset=16
          call_indirect $env.__indirect_function_table (type $t1)
        end
      end
    end
    local.get $p0)
  (func $prlrt::__prlt_string::__prlt_string_char_const*_ (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    (local $l2 i32) (local $l3 i32) (local $l4 i32)
    i32.const 12
    call $operator_new_unsigned_long_
    local.get $p1
    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
    local.tee $l4
    local.set $l2
    global.get $__stack_pointer
    i32.const 32
    i32.sub
    local.tee $p1
    global.set $__stack_pointer
    block $B0
      local.get $l2
      i32.load8_s offset=11
      i32.const 0
      i32.ge_s
      br_if $B0
      local.get $l2
      i32.load offset=4
      i32.const 65536
      i32.lt_u
      br_if $B0
      local.get $p1
      i32.const 16
      i32.add
      local.tee $l2
      global.get $__memory_base
      local.tee $l3
      i32.const 184
      i32.add
      local.get $p1
      local.get $l3
      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::basic_string<std::nullptr_t>_char_const*_
      local.tee $l3
      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_std::__2::operator+<char__std::__2::char_traits<char>__std::__2::allocator<char>>_char_const*__std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>&&_
      local.get $l2
      i32.const 26
      call $prlrt::gcl_exception::throw_exception_std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_const&__prlrt::ExceptionType_
      local.get $l2
      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
      local.get $l3
      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
    end
    local.get $p1
    i32.const 32
    i32.add
    global.set $__stack_pointer
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $p1
    global.set $__stack_pointer
    local.get $p0
    local.get $l4
    i32.store
    i32.const 16
    call $operator_new_unsigned_long_
    local.tee $l2
    local.get $l4
    i32.store offset=12
    local.get $l2
    global.get $__memory_base
    i32.const 1500
    i32.add
    i32.store
    local.get $l2
    i64.const 0
    i64.store offset=4 align=4
    local.get $p0
    local.get $l2
    i32.store offset=4
    local.get $p1
    i32.const 0
    i32.store offset=8
    local.get $p1
    i32.load offset=8
    local.set $l2
    local.get $p1
    i32.const 0
    i32.store offset=8
    local.get $l2
    if $I1
      local.get $l2
      call $std::__2::default_delete<prlrt::string_impl>::operator___prlrt::string_impl*__const
    end
    local.get $p1
    i32.const 16
    i32.add
    global.set $__stack_pointer
    local.get $p0)
  (func $void_prlrt::__prlt___debug::__prli_print<prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___5___prlrt::__prlt_bool>_unsigned_int__char_const*__prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___5___prlrt::__prlt_bool&&__const (type $t16) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (param $p4 i32) (param $p5 i32) (param $p6 i32) (param $p7 i32) (param $p8 i32) (param $p9 i32) (param $p10 i32)
    (local $l11 i32) (local $l12 i32) (local $l13 i32) (local $l14 i32)
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $l11
    global.set $__stack_pointer
    local.get $p2
    local.get $l11
    call $prlrt::____longint<_short_256>::get_serialize_size___const
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::vector_unsigned_long_
    local.tee $p2
    i32.load
    call $prlrt::____longint<_short_256>::serialize_out_unsigned_char*__bool__const
    local.get $p1
    local.get $p2
    i32.load
    local.tee $p1
    local.get $p2
    i32.load offset=4
    local.get $p1
    i32.sub
    call $GCLDebugPrintBufferAppendSerializedData
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $l12
    global.set $__stack_pointer
    local.get $p4
    local.get $l12
    local.get $p4
    call $prlrt::__prlt_string::get_serialize_size___const
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::vector_unsigned_long_
    local.tee $p1
    i32.load
    call $prlrt::__prlt_string::serialize_out_unsigned_char*__bool__const
    local.get $p3
    local.get $p1
    i32.load
    local.tee $p3
    local.get $p1
    i32.load offset=4
    local.get $p3
    i32.sub
    call $GCLDebugPrintBufferAppendSerializedData
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $l13
    global.set $__stack_pointer
    local.get $p6
    local.get $l13
    call $prlrt::____longint<_short_256>::get_serialize_size___const
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::vector_unsigned_long_
    local.tee $p3
    i32.load
    call $prlrt::____longint<_short_256>::serialize_out_unsigned_char*__bool__const
    local.get $p5
    local.get $p3
    i32.load
    local.tee $p4
    local.get $p3
    i32.load offset=4
    local.get $p4
    i32.sub
    call $GCLDebugPrintBufferAppendSerializedData
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $p6
    global.set $__stack_pointer
    local.get $p8
    local.get $p6
    local.get $p8
    call $prlrt::__prlt_string::get_serialize_size___const
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::vector_unsigned_long_
    local.tee $p4
    i32.load
    call $prlrt::__prlt_string::serialize_out_unsigned_char*__bool__const
    local.get $p7
    local.get $p4
    i32.load
    local.tee $p5
    local.get $p4
    i32.load offset=4
    local.get $p5
    i32.sub
    call $GCLDebugPrintBufferAppendSerializedData
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $p7
    global.set $__stack_pointer
    global.get $__memory_base
    i32.const 2004
    i32.add
    i32.load
    i64.load16_u offset=68
    call $prlrt::burn_gas_unsigned_long_long_
    local.get $p7
    i32.const 1
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::vector_unsigned_long_
    local.tee $p5
    i32.load
    local.set $p8
    global.get $__memory_base
    i32.const 2004
    i32.add
    i32.load
    local.tee $l14
    i64.load16_u offset=74
    local.get $l14
    i64.load16_u offset=70
    i64.add
    call $prlrt::burn_gas_unsigned_long_long_
    local.get $p8
    local.get $p10
    i32.load8_u
    i32.store8
    local.get $p9
    local.get $p5
    i32.load
    local.tee $p8
    local.get $p5
    i32.load offset=4
    local.get $p8
    i32.sub
    call $GCLDebugPrintBufferAppendSerializedData
    local.get $p0
    call $prlrt::__prlt___debug::__prli_print_unsigned_int__const
    local.get $p5
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::~vector__
    local.get $p7
    i32.const 16
    i32.add
    global.set $__stack_pointer
    local.get $p4
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::~vector__
    local.get $p6
    i32.const 16
    i32.add
    global.set $__stack_pointer
    local.get $p3
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::~vector__
    local.get $l13
    i32.const 16
    i32.add
    global.set $__stack_pointer
    local.get $p1
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::~vector__
    local.get $l12
    i32.const 16
    i32.add
    global.set $__stack_pointer
    local.get $p2
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::~vector__
    local.get $l11
    i32.const 16
    i32.add
    global.set $__stack_pointer)
  (func $void_prlrt::__prlt___debug::__prli_print<prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string__char_const__&___7___prlrt::____longint<_short_256>>_unsigned_int__char_const*__prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&__char_const__&___7___prlrt::__prlt_string&&__char_const__&___7___prlrt::____longint<_short_256>&&__const (type $t16) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (param $p4 i32) (param $p5 i32) (param $p6 i32) (param $p7 i32) (param $p8 i32) (param $p9 i32) (param $p10 i32)
    (local $l11 i32) (local $l12 i32) (local $l13 i32)
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $l11
    global.set $__stack_pointer
    local.get $p2
    local.get $l11
    call $prlrt::____longint<_short_256>::get_serialize_size___const
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::vector_unsigned_long_
    local.tee $p2
    i32.load
    call $prlrt::____longint<_short_256>::serialize_out_unsigned_char*__bool__const
    local.get $p1
    local.get $p2
    i32.load
    local.tee $p1
    local.get $p2
    i32.load offset=4
    local.get $p1
    i32.sub
    call $GCLDebugPrintBufferAppendSerializedData
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $l12
    global.set $__stack_pointer
    local.get $p4
    local.get $l12
    local.get $p4
    call $prlrt::__prlt_string::get_serialize_size___const
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::vector_unsigned_long_
    local.tee $p1
    i32.load
    call $prlrt::__prlt_string::serialize_out_unsigned_char*__bool__const
    local.get $p3
    local.get $p1
    i32.load
    local.tee $p3
    local.get $p1
    i32.load offset=4
    local.get $p3
    i32.sub
    call $GCLDebugPrintBufferAppendSerializedData
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $l13
    global.set $__stack_pointer
    local.get $p6
    local.get $l13
    call $prlrt::____longint<_short_256>::get_serialize_size___const
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::vector_unsigned_long_
    local.tee $p3
    i32.load
    call $prlrt::____longint<_short_256>::serialize_out_unsigned_char*__bool__const
    local.get $p5
    local.get $p3
    i32.load
    local.tee $p4
    local.get $p3
    i32.load offset=4
    local.get $p4
    i32.sub
    call $GCLDebugPrintBufferAppendSerializedData
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $p6
    global.set $__stack_pointer
    local.get $p8
    local.get $p6
    local.get $p8
    call $prlrt::__prlt_string::get_serialize_size___const
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::vector_unsigned_long_
    local.tee $p4
    i32.load
    call $prlrt::__prlt_string::serialize_out_unsigned_char*__bool__const
    local.get $p7
    local.get $p4
    i32.load
    local.tee $p5
    local.get $p4
    i32.load offset=4
    local.get $p5
    i32.sub
    call $GCLDebugPrintBufferAppendSerializedData
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $p7
    global.set $__stack_pointer
    local.get $p10
    local.get $p7
    call $prlrt::____longint<_short_256>::get_serialize_size___const
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::vector_unsigned_long_
    local.tee $p5
    i32.load
    call $prlrt::____longint<_short_256>::serialize_out_unsigned_char*__bool__const
    local.get $p9
    local.get $p5
    i32.load
    local.tee $p8
    local.get $p5
    i32.load offset=4
    local.get $p8
    i32.sub
    call $GCLDebugPrintBufferAppendSerializedData
    local.get $p0
    call $prlrt::__prlt___debug::__prli_print_unsigned_int__const
    local.get $p5
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::~vector__
    local.get $p7
    i32.const 16
    i32.add
    global.set $__stack_pointer
    local.get $p4
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::~vector__
    local.get $p6
    i32.const 16
    i32.add
    global.set $__stack_pointer
    local.get $p3
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::~vector__
    local.get $l13
    i32.const 16
    i32.add
    global.set $__stack_pointer
    local.get $p1
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::~vector__
    local.get $l12
    i32.const 16
    i32.add
    global.set $__stack_pointer
    local.get $p2
    call $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::~vector__
    local.get $l11
    i32.const 16
    i32.add
    global.set $__stack_pointer)
  (func $Contract_chsimu_Token_6_ContractCallEntry (type $t11) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (result i32)
    i32.const 4099)
  (func $Contract_chsimu_Token_6_CreateInstance (type $t19) (param $p0 i32) (param $p1 i64) (param $p2 i32) (param $p3 i32) (param $p4 i64) (result i32)
    global.get $__memory_base
    i32.const 1992
    i32.add
    local.get $p4
    i64.store
    i32.const 0
    local.set $p2
    local.get $p3
    i32.eqz
    if $I0
      global.get $__memory_base
      i32.const 2008
      i32.add
      local.get $p0
      i32.store
      i32.const 40
      call $operator_new_unsigned_long_
      call $NS_chsimu_Token_6::__prlt_Token::__prlt_Token__
      call $NS_chsimu_Token_6::__prlt_Token::__prlt_Token__
      local.tee $p2
      local.get $p1
      i64.store
    end
    local.get $p2)
  (func $NS_chsimu_Token_6::__prlt_Token::__prlt_Token__ (type $t0) (param $p0 i32) (result i32)
    (local $l1 i32) (local $l2 i32) (local $l3 i32)
    local.get $p0
    i64.const 0
    i64.store
    i32.const 48
    call $operator_new_unsigned_long_
    i32.const 44
    call $memset
    local.tee $l3
    i32.const 1065353216
    i32.store offset=44
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $l2
    global.set $__stack_pointer
    local.get $p0
    local.get $l3
    i32.store offset=12
    i32.const 16
    call $operator_new_unsigned_long_
    local.tee $l1
    local.get $l3
    i32.store offset=12
    local.get $l1
    global.get $__memory_base
    i32.const 1540
    i32.add
    i32.store
    local.get $l1
    i64.const 0
    i64.store offset=4 align=4
    local.get $p0
    local.get $l1
    i32.store offset=16
    local.get $l2
    i32.const 0
    i32.store offset=8
    local.get $l2
    i32.load offset=8
    local.set $l1
    local.get $l2
    i32.const 0
    i32.store offset=8
    local.get $l1
    if $I0
      local.get $l1
      call $std::__2::default_delete<prlrt::____array_impl<prlrt::__prlt_token>>::operator___prlrt::____array_impl<prlrt::__prlt_token>*__const
    end
    local.get $l2
    i32.const 16
    i32.add
    global.set $__stack_pointer
    local.get $p0
    i32.const 20
    i32.add
    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__zero__
    local.get $p0)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__zero__ (type $t1) (param $p0 i32)
    (local $l1 i32)
    loop $L0
      local.get $l1
      i32.const 3
      i32.ne
      if $I1
        local.get $p0
        local.get $l1
        i32.const 2
        i32.shl
        i32.add
        i32.const 0
        i32.store
        local.get $l1
        i32.const 1
        i32.add
        local.set $l1
        br $L0
      end
    end)
  (func $Contract_chsimu_Token_6_DestroyInstance (type $t1) (param $p0 i32)
    (local $l1 i32)
    global.get $__memory_base
    i32.const 2000
    i32.add
    local.tee $l1
    i32.const 0
    i32.store8
    local.get $p0
    if $I0
      local.get $p0
      i32.const 20
      i32.add
      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
      local.get $p0
      i32.const 12
      i32.add
      call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
      drop
    end
    local.get $p0
    call $free
    local.get $l1
    i32.const 1
    i32.store8)
  (func $Contract_chsimu_Token_6_MapContractContextToInstance (type $t11) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (result i32)
    i32.const 0
    local.set $p0
    block $B0
      block $B1
        local.get $p1
        i32.const 1
        i32.sub
        br_table $B1 $B1 $B1 $B1 $B1 $B1 $B1 $B1 $B1 $B1 $B0
      end
      local.get $p3
      i32.eqz
      local.set $p0
    end
    local.get $p0)
  (func $Contract_chsimu_Token_6_GetContractContextSerializeSize (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    i32.const 0)
  (func $Contract_chsimu_Token_6_SerializeOutContractContext (type $t9) (param $p0 i32) (param $p1 i32) (param $p2 i32) (result i32)
    i32.const 5
    i32.const 0
    local.get $p1
    i32.const 1
    i32.sub
    i32.const 255
    i32.and
    i32.const 10
    i32.ge_u
    select)
  (func $Contract_chsimu_Token_6_InitGasTable (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    global.get $__memory_base
    i32.const 2004
    i32.add
    local.get $p0
    i32.store
    i32.const 0)
  (func $Contract_chsimu_Token_6_GetRemainingGas (type $t13) (result i64)
    global.get $__memory_base
    i32.const 1992
    i32.add
    i64.load)
  (func $Contract_chsimu_Token_6_SetRemainingGas (type $t15) (param $p0 i64) (result i32)
    global.get $__memory_base
    i32.const 1992
    i32.add
    local.get $p0
    i64.store
    i32.const 0)
  (func $prlrt::gcl_exception::~gcl_exception__ (type $t1) (param $p0 i32)
    local.get $p0
    call $std::runtime_error::~runtime_error__
    call $free)
  (func $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::~__shared_ptr_pointer__ (type $t1) (param $p0 i32)
    local.get $p0
    call $free)
  (func $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::__on_zero_shared__ (type $t1) (param $p0 i32)
    local.get $p0
    i32.load offset=12
    call $std::__2::default_delete<prlrt::____token_impl>::operator___prlrt::____token_impl*__const)
  (func $std::__2::default_delete<prlrt::____token_impl>::operator___prlrt::____token_impl*__const (type $t1) (param $p0 i32)
    (local $l1 i32) (local $l2 i32) (local $l3 i32) (local $l4 i32) (local $l5 i32) (local $l6 i32)
    local.get $p0
    if $I0
      global.get $__stack_pointer
      i32.const 16
      i32.sub
      local.tee $l3
      global.set $__stack_pointer
      global.get $__memory_base
      i32.const 2000
      i32.add
      local.tee $l4
      i32.const 0
      i32.store8
      block $B1
        local.get $p0
        i32.load8_u offset=24
        br_if $B1
        local.get $l3
        call $prlrt::__prlt_bigint::__prlt_bigint_long_long_
        local.set $l1
        global.get $__memory_base
        i32.const 2004
        i32.add
        i32.load
        i64.load16_u offset=24
        local.get $p0
        i32.const 8
        i32.add
        local.tee $l2
        call $prlrt::__prlt_bigint::gas_coefficient___const
        local.tee $l5
        local.get $l1
        call $prlrt::__prlt_bigint::gas_coefficient___const
        local.tee $l6
        local.get $l5
        local.get $l6
        i32.gt_u
        select
        i64.extend_i32_u
        i64.mul
        call $prlrt::burn_gas_unsigned_long_long_
        local.get $l2
        i64.load
        local.get $l1
        i64.load
        call $GCLBigintCompare
        i32.const 0
        i32.gt_s
        local.set $l2
        local.get $l1
        i64.load
        call $GCLReleaseBigint
        local.get $l2
        i32.eqz
        br_if $B1
        local.get $p0
        i64.load
        local.get $p0
        i64.load offset=8
        call $GCLReportOrphanToken
      end
      local.get $l4
      i32.const 1
      i32.store8
      local.get $p0
      i64.load offset=8
      call $GCLReleaseBigint
      local.get $l3
      i32.const 16
      i32.add
      global.set $__stack_pointer
    end
    local.get $p0
    call $free)
  (func $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::__get_deleter_std::type_info_const&__const (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    local.get $p0
    i32.const 12
    i32.add
    i32.const 0
    local.get $p1
    i32.load offset=4
    global.get $__memory_base
    i32.const 416
    i32.add
    i32.eq
    select)
  (func $prlrt::__prlt_token::__prlt_token_prlrt::__prlt_token_const&_ (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    (local $l2 i32) (local $l3 i32)
    local.get $p0
    i64.const 0
    i64.store align=4
    global.get $__stack_pointer
    i32.const 16
    i32.sub
    local.tee $l2
    global.set $__stack_pointer
    local.get $p1
    i32.load
    local.set $l3
    local.get $l2
    local.get $p1
    i32.load offset=4
    local.tee $p1
    i32.store offset=12
    local.get $p1
    if $I0 (result i32)
      local.get $p1
      local.get $p1
      i32.load offset=4
      i32.const 1
      i32.add
      i32.store offset=4
      local.get $l2
      i32.load offset=12
    else
      i32.const 0
    end
    local.set $p1
    local.get $l2
    local.get $p0
    i32.load
    i32.store offset=8
    local.get $p0
    local.get $l3
    i32.store
    local.get $l2
    local.get $p0
    i32.load offset=4
    i32.store offset=12
    local.get $p0
    local.get $p1
    i32.store offset=4
    local.get $l2
    i32.const 8
    i32.add
    call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
    drop
    local.get $l2
    i32.const 16
    i32.add
    global.set $__stack_pointer
    local.get $p0)
  (func $std::__2::vector<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>>::__recommend_unsigned_long__const (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    (local $l2 i32)
    local.get $p1
    i32.const 536870912
    i32.ge_u
    if $I0
      call $std::__2::vector<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>>::__throw_length_error___const
      unreachable
    end
    i32.const 536870911
    local.get $p0
    i32.load offset=8
    local.get $p0
    i32.load
    i32.sub
    local.tee $p0
    i32.const 2
    i32.shr_s
    local.tee $l2
    local.get $p1
    local.get $p1
    local.get $l2
    i32.lt_u
    select
    local.get $p0
    i32.const 2147483640
    i32.ge_u
    select)
  (func $std::__2::__split_buffer<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>&>::__split_buffer_unsigned_long__unsigned_long__std::__2::allocator<prlrt::__prlt_token>&_ (type $t11) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (result i32)
    (local $l4 i32)
    local.get $p0
    i32.const 0
    i32.store offset=12
    local.get $p0
    local.get $p3
    i32.store offset=16
    local.get $p1
    if $I0
      local.get $p1
      i32.const 536870912
      i32.ge_u
      if $I1
        call $__cxa_allocate_exception
        local.set $p0
        global.get $GOT.data.internal.vtable_for_std::bad_array_new_length
        local.set $p1
        global.get $GOT.data.internal.vtable_for_std::bad_alloc
        local.set $p2
        local.get $p0
        call $std::exception::exception__
        local.tee $p0
        local.get $p2
        i32.const 8
        i32.add
        i32.store
        local.get $p0
        local.get $p1
        i32.const 8
        i32.add
        i32.store
        local.get $p0
        call $__cxa_throw
        unreachable
      end
      local.get $p1
      i32.const 3
      i32.shl
      call $operator_new_unsigned_long_
      local.set $l4
    end
    local.get $p0
    local.get $l4
    i32.store
    local.get $p0
    local.get $l4
    local.get $p2
    i32.const 3
    i32.shl
    i32.add
    local.tee $p2
    i32.store offset=8
    local.get $p0
    local.get $l4
    local.get $p1
    i32.const 3
    i32.shl
    i32.add
    i32.store offset=12
    local.get $p0
    local.get $p2
    i32.store offset=4
    local.get $p0)
  (func $std::__2::vector<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>>::__swap_out_circular_buffer_std::__2::__split_buffer<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>&>&_ (type $t3) (param $p0 i32) (param $p1 i32)
    (local $l2 i32) (local $l3 i32)
    local.get $p0
    i32.load
    local.set $l3
    local.get $p0
    i32.load offset=4
    local.set $l2
    loop $L0
      local.get $l2
      local.get $l3
      i32.ne
      if $I1
        local.get $p1
        i32.load offset=4
        i32.const 8
        i32.sub
        local.get $l2
        i32.const 8
        i32.sub
        local.tee $l2
        call $prlrt::__prlt_token::__prlt_token_prlrt::__prlt_token_const&_
        drop
        local.get $p1
        local.get $p1
        i32.load offset=4
        i32.const 8
        i32.sub
        i32.store offset=4
        br $L0
      end
    end
    local.get $p0
    i32.load
    local.set $l2
    local.get $p0
    local.get $p1
    i32.load offset=4
    i32.store
    local.get $p1
    local.get $l2
    i32.store offset=4
    local.get $p0
    i32.load offset=4
    local.set $l2
    local.get $p0
    local.get $p1
    i32.load offset=8
    i32.store offset=4
    local.get $p1
    local.get $l2
    i32.store offset=8
    local.get $p0
    i32.load offset=8
    local.set $l2
    local.get $p0
    local.get $p1
    i32.load offset=12
    i32.store offset=8
    local.get $p1
    local.get $l2
    i32.store offset=12
    local.get $p1
    local.get $p1
    i32.load offset=4
    i32.store)
  (func $std::__2::__split_buffer<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>&>::~__split_buffer__ (type $t1) (param $p0 i32)
    (local $l1 i32) (local $l2 i32)
    local.get $p0
    i32.load offset=4
    local.set $l2
    loop $L0
      local.get $l2
      local.get $p0
      i32.load offset=8
      local.tee $l1
      i32.ne
      if $I1
        local.get $p0
        local.get $l1
        i32.const 8
        i32.sub
        local.tee $l1
        i32.store offset=8
        local.get $l1
        call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
        drop
        br $L0
      end
    end
    local.get $p0
    i32.load
    local.tee $p0
    if $I2
      local.get $p0
      call $free
    end)
  (func $std::__2::vector<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>>::__throw_length_error___const (type $t5)
    global.get $__memory_base
    i32.const 38
    i32.add
    call $std::__2::__throw_length_error_char_const*_
    unreachable)
  (func $std::__2::__throw_length_error_char_const*_ (type $t1) (param $p0 i32)
    (local $l1 i32) (local $l2 i32) (local $l3 i32)
    call $__cxa_allocate_exception
    local.set $l1
    global.get $GOT.data.internal.vtable_for_std::length_error
    local.set $l2
    global.get $GOT.data.internal.vtable_for_std::logic_error
    local.set $l3
    local.get $l1
    call $std::exception::exception__
    local.tee $l1
    local.get $l3
    i32.const 8
    i32.add
    i32.store
    local.get $l1
    i32.const 4
    i32.add
    local.get $p0
    call $std::__2::__libcpp_refstring::__libcpp_refstring_char_const*_
    local.get $l1
    local.tee $p0
    local.get $l2
    i32.const 8
    i32.add
    i32.store
    local.get $p0
    call $__cxa_throw
    unreachable)
  (func $prlrt::____longint<_short_256>::get_serialize_size___const (type $t10) (result i32)
    global.get $__memory_base
    i32.const 2004
    i32.add
    i32.load
    i64.load16_u offset=68
    call $prlrt::burn_gas_unsigned_long_long_
    i32.const 32)
  (func $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::vector_unsigned_long_ (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    (local $l2 i32)
    local.get $p0
    i32.const 0
    i32.store offset=8
    local.get $p0
    i64.const 0
    i64.store align=4
    local.get $p1
    if $I0
      local.get $p1
      i32.const 0
      i32.lt_s
      if $I1
        call $std::__2::vector<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>>::__throw_length_error___const
        unreachable
      end
      local.get $p0
      local.get $p1
      call $operator_new_unsigned_long_
      local.tee $l2
      i32.store
      local.get $p0
      local.get $l2
      i32.store offset=4
      local.get $p0
      local.get $p1
      local.get $l2
      i32.add
      i32.store offset=8
      local.get $p1
      local.get $p0
      i32.load offset=4
      local.tee $l2
      i32.add
      local.set $p1
      loop $L2
        local.get $p1
        local.get $l2
        i32.eq
        if $I3
          local.get $p0
          local.get $p1
          i32.store offset=4
        else
          local.get $l2
          i32.const 0
          i32.store8
          local.get $l2
          i32.const 1
          i32.add
          local.set $l2
          br $L2
        end
      end
    end
    local.get $p0)
  (func $prlrt::____longint<_short_256>::serialize_out_unsigned_char*__bool__const (type $t3) (param $p0 i32) (param $p1 i32)
    (local $l2 i32)
    global.get $__memory_base
    i32.const 2004
    i32.add
    i32.load
    local.tee $l2
    i64.load16_u offset=74
    i64.const 5
    i64.shl
    local.get $l2
    i64.load16_u offset=70
    i64.add
    call $prlrt::burn_gas_unsigned_long_long_
    local.get $p1
    local.get $p0
    i64.load offset=24 align=1
    i64.store offset=24 align=1
    local.get $p1
    local.get $p0
    i64.load offset=16 align=1
    i64.store offset=16 align=1
    local.get $p1
    local.get $p0
    i64.load offset=8 align=1
    i64.store offset=8 align=1
    local.get $p1
    local.get $p0
    i64.load align=1
    i64.store align=1)
  (func $std::__2::vector<unsigned_char__std::__2::allocator<unsigned_char>>::~vector__ (type $t1) (param $p0 i32)
    (local $l1 i32)
    local.get $p0
    i32.load
    local.tee $l1
    if $I0
      local.get $p0
      local.get $l1
      i32.store offset=4
      local.get $l1
      call $free
    end)
  (func $prlrt::____longint<_short_256>::eq_prlrt::____longint<_short_256>_const&__const (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    local.get $p0
    local.get $p1
    call $GCLLongInt_Compare_256
    i32.eqz)
  (func $prlrt::__prlt_string::get_serialize_size___const (type $t0) (param $p0 i32) (result i32)
    global.get $__memory_base
    i32.const 2004
    i32.add
    i32.load
    i64.load16_u offset=68
    call $prlrt::burn_gas_unsigned_long_long_
    local.get $p0
    i32.load
    local.tee $p0
    i32.load offset=4
    local.get $p0
    i32.load8_u offset=11
    local.tee $p0
    local.get $p0
    i32.const 24
    i32.shl
    i32.const 24
    i32.shr_s
    i32.const 0
    i32.lt_s
    select
    i32.const 65535
    i32.and
    i32.const 2
    i32.add)
  (func $prlrt::__prlt_string::serialize_out_unsigned_char*__bool__const (type $t3) (param $p0 i32) (param $p1 i32)
    (local $l2 i32) (local $l3 i32)
    global.get $__memory_base
    i32.const 2004
    i32.add
    i32.load
    local.tee $l2
    i64.load16_u offset=74
    local.get $p0
    i32.load
    local.tee $l3
    i32.load offset=4
    local.get $l3
    i32.load8_u offset=11
    local.tee $l3
    local.get $l3
    i32.const 24
    i32.shl
    i32.const 24
    i32.shr_s
    i32.const 0
    i32.lt_s
    select
    i32.const 65535
    i32.and
    i32.const 2
    i32.add
    i64.extend_i32_u
    i64.mul
    local.get $l2
    i64.load16_u offset=70
    i64.add
    call $prlrt::burn_gas_unsigned_long_long_
    local.get $p1
    local.get $p0
    i32.load
    local.tee $p0
    i32.load offset=4
    local.get $p0
    i32.load8_u offset=11
    local.tee $l2
    local.get $l2
    i32.const 24
    i32.shl
    i32.const 24
    i32.shr_s
    i32.const 0
    i32.lt_s
    select
    i32.store16
    local.get $p0
    i32.load offset=4
    local.get $p0
    i32.load8_u offset=11
    local.tee $l2
    local.get $l2
    i32.const 24
    i32.shl
    i32.const 24
    i32.shr_s
    i32.const 0
    i32.lt_s
    local.tee $l2
    select
    i32.const 65535
    i32.and
    local.tee $l3
    if $I0
      local.get $p1
      i32.const 2
      i32.add
      local.get $p0
      i32.load
      local.get $p0
      local.get $l2
      select
      local.get $l3
      call $__memcpy
      drop
    end)
  (func $prlrt::__prlt___debug::__prli_print_unsigned_int__const (type $t1) (param $p0 i32)
    global.get $__memory_base
    i32.const 2004
    i32.add
    i32.load
    i64.load16_u offset=90
    call $prlrt::burn_gas_unsigned_long_long_
    local.get $p0
    call $GCLDebugPrintOutputBuffer)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>_std::__2::operator+<char__std::__2::char_traits<char>__std::__2::allocator<char>>_char_const*__std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>&&_ (type $t4) (param $p0 i32) (param $p1 i32) (param $p2 i32)
    (local $l3 i32) (local $l4 i32) (local $l5 i32) (local $l6 i32) (local $l7 i32) (local $l8 i32) (local $l9 i32) (local $l10 i32) (local $l11 i32) (local $l12 i32)
    local.get $p0
    block $B0 (result i32)
      local.get $p1
      call $strlen
      local.set $l4
      global.get $__stack_pointer
      i32.const 16
      i32.sub
      local.tee $l9
      global.set $__stack_pointer
      block $B1 (result i32)
        local.get $p2
        call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__is_long___const
        if $I2
          local.get $p2
          i32.load offset=4
          br $B1
        end
        local.get $p2
        i32.load8_u offset=11
      end
      local.tee $l5
      i32.const 0
      i32.ge_u
      if $I3
        block $B4
          local.get $l4
          local.get $p2
          call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__is_long___const
          if $I5 (result i32)
            local.get $p2
            call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__get_long_cap___const
            i32.const 1
            i32.sub
          else
            i32.const 10
          end
          local.tee $l7
          local.get $l5
          i32.sub
          i32.le_u
          if $I6
            local.get $l4
            i32.eqz
            br_if $B4
            local.get $p2
            call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__get_pointer___const
            local.tee $l3
            local.get $l5
            if $I7 (result i32)
              local.get $l3
              local.get $l4
              i32.add
              local.get $l3
              local.get $l5
              call $std::__2::char_traits<char>::move_char*__char_const*__unsigned_long_
              local.get $p1
              local.get $l4
              i32.const 0
              local.get $l3
              local.get $l5
              i32.add
              local.get $p1
              i32.gt_u
              select
              i32.const 0
              local.get $p1
              local.get $l3
              i32.ge_u
              select
              i32.add
            else
              local.get $p1
            end
            local.get $l4
            call $std::__2::char_traits<char>::move_char*__char_const*__unsigned_long_
            local.get $l4
            local.get $l5
            i32.add
            local.set $p1
            block $B8
              local.get $p2
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__is_long___const
              if $I9
                local.get $p2
                local.get $p1
                call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__set_long_size_unsigned_long_
                br $B8
              end
              local.get $p2
              local.get $p1
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__set_short_size_unsigned_long_
            end
            local.get $l9
            i32.const 0
            i32.store8 offset=15
            local.get $p1
            local.get $l3
            i32.add
            local.get $l9
            i32.const 15
            i32.add
            call $std::__2::char_traits<char>::assign_char&__char_const&_
            br $B4
          end
          global.get $__stack_pointer
          i32.const 16
          i32.sub
          local.tee $l3
          global.set $__stack_pointer
          block $B10
            local.get $l4
            local.get $l5
            i32.add
            local.get $l7
            i32.sub
            local.tee $l6
            i32.const -17
            local.tee $l8
            local.get $l7
            i32.const -1
            i32.xor
            i32.add
            i32.le_u
            if $I11
              local.get $p2
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__get_pointer___const
              local.set $l10
              local.get $l7
              i32.const 2147483623
              i32.lt_u
              if $I12
                local.get $l3
                local.get $l7
                i32.const 1
                i32.shl
                i32.store offset=8
                local.get $l3
                local.get $l6
                local.get $l7
                i32.add
                i32.store offset=12
                global.get $__stack_pointer
                i32.const 16
                i32.sub
                local.tee $l6
                global.set $__stack_pointer
                local.get $l3
                i32.const 12
                i32.add
                local.tee $l8
                i32.load
                local.get $l3
                i32.const 8
                i32.add
                local.tee $l11
                i32.load
                i32.lt_u
                local.set $l12
                local.get $l6
                i32.const 16
                i32.add
                global.set $__stack_pointer
                local.get $l11
                local.get $l8
                local.get $l12
                select
                i32.load
                call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__recommend_unsigned_long_
                i32.const 1
                i32.add
                local.set $l8
              end
              local.get $l8
              call $operator_new_unsigned_long_
              local.set $l6
              local.get $l4
              if $I13
                local.get $l6
                local.get $p1
                local.get $l4
                call $std::__2::char_traits<char>::copy_char*__char_const*__unsigned_long_
              end
              local.get $l5
              if $I14
                local.get $l4
                local.get $l6
                i32.add
                local.get $l10
                local.get $l5
                call $std::__2::char_traits<char>::copy_char*__char_const*__unsigned_long_
              end
              local.get $l7
              i32.const 10
              i32.ne
              if $I15
                local.get $l10
                call $free
              end
              local.get $p2
              local.get $l6
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__set_long_pointer_char*_
              local.get $p2
              local.get $l8
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__set_long_cap_unsigned_long_
              local.get $p2
              local.get $l4
              local.get $l5
              i32.add
              local.tee $p1
              call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__set_long_size_unsigned_long_
              local.get $l3
              i32.const 0
              i32.store8 offset=7
              local.get $p1
              local.get $l6
              i32.add
              local.get $l3
              i32.const 7
              i32.add
              call $std::__2::char_traits<char>::assign_char&__char_const&_
              local.get $l3
              i32.const 16
              i32.add
              global.set $__stack_pointer
              br $B10
            end
            call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__throw_length_error___const
            unreachable
          end
        end
        local.get $l9
        i32.const 16
        i32.add
        global.set $__stack_pointer
        local.get $p2
        br $B0
      end
      call $abort
      unreachable
    end
    local.tee $p1
    i64.load align=4
    i64.store align=4
    local.get $p0
    local.get $p1
    i32.load offset=8
    i32.store offset=8
    local.get $p1
    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__zero__)
  (func $std::__2::__shared_ptr_pointer<prlrt::string_impl*__std::__2::shared_ptr<prlrt::string_impl>::__shared_ptr_default_delete<prlrt::string_impl__prlrt::string_impl>__std::__2::allocator<prlrt::string_impl>>::__on_zero_shared__ (type $t1) (param $p0 i32)
    local.get $p0
    i32.load offset=12
    call $std::__2::default_delete<prlrt::string_impl>::operator___prlrt::string_impl*__const)
  (func $std::__2::default_delete<prlrt::string_impl>::operator___prlrt::string_impl*__const (type $t1) (param $p0 i32)
    local.get $p0
    if $I0
      local.get $p0
      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__
    end
    local.get $p0
    call $free)
  (func $std::__2::__shared_ptr_pointer<prlrt::string_impl*__std::__2::shared_ptr<prlrt::string_impl>::__shared_ptr_default_delete<prlrt::string_impl__prlrt::string_impl>__std::__2::allocator<prlrt::string_impl>>::__get_deleter_std::type_info_const&__const (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    local.get $p0
    i32.const 12
    i32.add
    i32.const 0
    local.get $p1
    i32.load offset=4
    global.get $__memory_base
    i32.const 632
    i32.add
    i32.eq
    select)
  (func $prlrt::____longint<_short_256>::lt_prlrt::____longint<_short_256>_const&__const (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    local.get $p0
    local.get $p1
    call $GCLLongInt_Compare_256
    i32.const -1
    i32.eq)
  (func $prlrt::____longint<_short_256>::gt_prlrt::____longint<_short_256>_const&__const (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    local.get $p0
    local.get $p1
    call $GCLLongInt_Compare_256
    i32.const 1
    i32.eq)
  (func $prlrt::____longint<_short_256>::isZero___const (type $t0) (param $p0 i32) (result i32)
    local.get $p0
    call $GCLLongInt_IsZero_256
    i32.const 0
    i32.ne)
  (func $prlrt::____longint<_short_256>::isMinValue___const (type $t0) (param $p0 i32) (result i32)
    (local $l1 i32) (local $l2 i32) (local $l3 i32)
    global.get $__stack_pointer
    i32.const 32
    i32.sub
    local.tee $l3
    global.set $__stack_pointer
    local.get $l3
    call $prlrt::LongIntInternal<256>::LongIntInternal__
    local.tee $l1
    global.get $__memory_base
    i32.const 745
    i32.add
    local.tee $l2
    i64.load align=1
    i64.store align=1
    local.get $l1
    local.get $l2
    i64.load offset=24 align=1
    i64.store offset=24 align=1
    local.get $l1
    local.get $l2
    i64.load offset=16 align=1
    i64.store offset=16 align=1
    local.get $l1
    local.get $l2
    i64.load offset=8 align=1
    i64.store offset=8 align=1
    local.get $p0
    local.get $l1
    call $prlrt::____longint<_short_256>::eq_prlrt::____longint<_short_256>_const&__const
    local.set $p0
    local.get $l3
    i32.const 32
    i32.add
    global.set $__stack_pointer
    local.get $p0)
  (func $std::__2::vector<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>>::__base_destruct_at_end_prlrt::__prlt_token*_ (type $t3) (param $p0 i32) (param $p1 i32)
    (local $l2 i32)
    local.get $p0
    i32.load offset=4
    local.set $l2
    loop $L0
      local.get $p1
      local.get $l2
      i32.eq
      i32.eqz
      if $I1
        local.get $l2
        i32.const 8
        i32.sub
        call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
        local.set $l2
        br $L0
      end
    end
    local.get $p0
    local.get $p1
    i32.store offset=4)
  (func $std::__2::__shared_ptr_pointer<prlrt::____array_impl<prlrt::__prlt_token>*__std::__2::shared_ptr<prlrt::____array_impl<prlrt::__prlt_token>>::__shared_ptr_default_delete<prlrt::____array_impl<prlrt::__prlt_token>__prlrt::____array_impl<prlrt::__prlt_token>>__std::__2::allocator<prlrt::____array_impl<prlrt::__prlt_token>>>::__on_zero_shared__ (type $t1) (param $p0 i32)
    local.get $p0
    i32.load offset=12
    call $std::__2::default_delete<prlrt::____array_impl<prlrt::__prlt_token>>::operator___prlrt::____array_impl<prlrt::__prlt_token>*__const)
  (func $std::__2::default_delete<prlrt::____array_impl<prlrt::__prlt_token>>::operator___prlrt::____array_impl<prlrt::__prlt_token>*__const (type $t1) (param $p0 i32)
    (local $l1 i32) (local $l2 i32) (local $l3 i32)
    local.get $p0
    if $I0
      local.get $p0
      i32.const 28
      i32.add
      local.tee $l3
      i32.load offset=8
      local.set $l1
      loop $L1
        local.get $l1
        if $I2
          local.get $l1
          i32.load
          local.set $l2
          local.get $l1
          i32.const 12
          i32.add
          call $std::__2::shared_ptr<prlrt::____token_impl>::~shared_ptr__
          drop
          local.get $l1
          call $free
          local.get $l2
          local.set $l1
          br $L1
        end
      end
      local.get $l3
      i32.load
      local.set $l2
      local.get $l3
      i32.const 0
      i32.store
      local.get $l2
      if $I3
        local.get $l2
        call $free
      end
      local.get $p0
      i32.load
      if $I4
        local.get $p0
        local.get $p0
        i32.load
        call $std::__2::vector<prlrt::__prlt_token__std::__2::allocator<prlrt::__prlt_token>>::__base_destruct_at_end_prlrt::__prlt_token*_
        local.get $p0
        i32.load
        call $free
      end
    end
    local.get $p0
    call $free)
  (func $std::__2::__shared_ptr_pointer<prlrt::____array_impl<prlrt::__prlt_token>*__std::__2::shared_ptr<prlrt::____array_impl<prlrt::__prlt_token>>::__shared_ptr_default_delete<prlrt::____array_impl<prlrt::__prlt_token>__prlrt::____array_impl<prlrt::__prlt_token>>__std::__2::allocator<prlrt::____array_impl<prlrt::__prlt_token>>>::__get_deleter_std::type_info_const&__const (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    local.get $p0
    i32.const 12
    i32.add
    i32.const 0
    local.get $p1
    i32.load offset=4
    global.get $__memory_base
    i32.const 933
    i32.add
    i32.eq
    select)
  (func $__memcpy (type $t9) (param $p0 i32) (param $p1 i32) (param $p2 i32) (result i32)
    (local $l3 i32)
    local.get $p2
    if $I0
      local.get $p0
      local.set $l3
      loop $L1
        local.get $l3
        local.get $p1
        i32.load8_u
        i32.store8
        local.get $l3
        i32.const 1
        i32.add
        local.set $l3
        local.get $p1
        i32.const 1
        i32.add
        local.set $p1
        local.get $p2
        i32.const 1
        i32.sub
        local.tee $p2
        br_if $L1
      end
    end
    local.get $p0)
  (func $memset (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    (local $l2 i32)
    local.get $p1
    if $I0
      local.get $p0
      local.set $l2
      loop $L1
        local.get $l2
        i32.const 0
        i32.store8
        local.get $l2
        i32.const 1
        i32.add
        local.set $l2
        local.get $p1
        i32.const 1
        i32.sub
        local.tee $p1
        br_if $L1
      end
    end
    local.get $p0)
  (func $abort (type $t5)
    i32.const 1
    call $__wasi_proc_exit
    unreachable)
  (func $__cxa_throw (type $t1) (param $p0 i32)
    call $abort
    unreachable)
  (func $__cxa_allocate_exception (type $t10) (result i32)
    call $abort
    unreachable)
  (func $__errno_location (type $t10) (result i32)
    global.get $__memory_base
    i32.const 2012
    i32.add)
  (func $strlen (type $t0) (param $p0 i32) (result i32)
    (local $l1 i32) (local $l2 i32) (local $l3 i32)
    block $B0
      local.get $p0
      local.tee $l1
      i32.const 3
      i32.and
      if $I1
        loop $L2
          local.get $l1
          i32.load8_u
          i32.eqz
          br_if $B0
          local.get $l1
          i32.const 1
          i32.add
          local.tee $l1
          i32.const 3
          i32.and
          br_if $L2
        end
      end
      loop $L3
        local.get $l1
        local.tee $l2
        i32.const 4
        i32.add
        local.set $l1
        local.get $l2
        i32.load
        local.tee $l3
        i32.const -1
        i32.xor
        local.get $l3
        i32.const 16843009
        i32.sub
        i32.and
        i32.const -2139062144
        i32.and
        i32.eqz
        br_if $L3
      end
      loop $L4
        local.get $l2
        local.tee $l1
        i32.const 1
        i32.add
        local.set $l2
        local.get $l1
        i32.load8_u
        br_if $L4
      end
    end
    local.get $l1
    local.get $p0
    i32.sub)
  (func $std::__2::__shared_count::~__shared_count__ (type $t0) (param $p0 i32) (result i32)
    local.get $p0)
  (func $long_std::__2::__libcpp_atomic_refcount_decrement<long>_long&_ (type $t0) (param $p0 i32) (result i32)
    local.get $p0
    local.get $p0
    i32.load
    i32.const 1
    i32.sub
    local.tee $p0
    i32.store
    local.get $p0)
  (func $operator_new_unsigned_long_ (type $t0) (param $p0 i32) (result i32)
    (local $l1 i32)
    local.get $p0
    i32.const 1
    local.get $p0
    select
    local.set $p0
    block $B0
      loop $L1
        local.get $p0
        call $malloc
        local.tee $l1
        br_if $B0
        global.get $GOT.data.internal.__cxa_new_handler
        i32.load
        local.tee $l1
        if $I2
          local.get $l1
          call_indirect $env.__indirect_function_table (type $t5)
          br $L1
        end
      end
      call $abort
      unreachable
    end
    local.get $l1)
  (func $std::exception::exception__ (type $t0) (param $p0 i32) (result i32)
    local.get $p0
    global.get $GOT.data.internal.vtable_for_std::exception
    i32.const 8
    i32.add
    i32.store
    local.get $p0)
  (func $std::__2::__libcpp_refstring::__libcpp_refstring_char_const*_ (type $t3) (param $p0 i32) (param $p1 i32)
    (local $l2 i32) (local $l3 i32)
    local.get $p1
    call $strlen
    local.tee $l2
    i32.const 13
    i32.add
    call $operator_new_unsigned_long_
    local.tee $l3
    i32.const 0
    i32.store offset=8
    local.get $l3
    local.get $l2
    i32.store offset=4
    local.get $l3
    local.get $l2
    i32.store
    local.get $p0
    local.get $l3
    i32.const 12
    i32.add
    local.get $p1
    local.get $l2
    i32.const 1
    i32.add
    call $__memcpy
    i32.store)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__get_pointer___const (type $t0) (param $p0 i32) (result i32)
    local.get $p0
    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__is_long___const
    if $I0
      local.get $p0
      i32.load
      return
    end
    local.get $p0)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__is_long___const (type $t0) (param $p0 i32) (result i32)
    local.get $p0
    i32.load8_u offset=11
    i32.const 7
    i32.shr_u)
  (func $std::__2::char_traits<char>::move_char*__char_const*__unsigned_long_ (type $t4) (param $p0 i32) (param $p1 i32) (param $p2 i32)
    local.get $p2
    if $I0
      block $B1
        local.get $p0
        local.get $p1
        i32.lt_u
        if $I2
          local.get $p0
          local.get $p1
          local.get $p2
          call $__memcpy
          drop
          br $B1
        end
        local.get $p2
        if $I3
          local.get $p0
          local.get $p2
          i32.add
          local.set $p0
          local.get $p1
          local.get $p2
          i32.add
          local.set $p1
          loop $L4
            local.get $p0
            i32.const 1
            i32.sub
            local.tee $p0
            local.get $p1
            i32.const 1
            i32.sub
            local.tee $p1
            i32.load8_u
            i32.store8
            local.get $p2
            i32.const 1
            i32.sub
            local.tee $p2
            br_if $L4
          end
        end
      end
    end)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__get_long_cap___const (type $t0) (param $p0 i32) (result i32)
    local.get $p0
    i32.load offset=8
    i32.const 2147483647
    i32.and)
  (func $std::__2::char_traits<char>::assign_char&__char_const&_ (type $t3) (param $p0 i32) (param $p1 i32)
    local.get $p0
    local.get $p1
    i32.load8_u
    i32.store8)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__recommend_unsigned_long_ (type $t0) (param $p0 i32) (result i32)
    local.get $p0
    i32.const 11
    i32.ge_u
    if $I0 (result i32)
      local.get $p0
      i32.const 16
      i32.add
      i32.const -16
      i32.and
      local.tee $p0
      local.get $p0
      i32.const 1
      i32.sub
      local.tee $p0
      local.get $p0
      i32.const 11
      i32.eq
      select
    else
      i32.const 10
    end)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__invalidate_all_iterators__ (type $t1) (param $p0 i32)
    nop)
  (func $std::__2::char_traits<char>::copy_char*__char_const*__unsigned_long_ (type $t4) (param $p0 i32) (param $p1 i32) (param $p2 i32)
    local.get $p2
    if $I0
      local.get $p0
      local.get $p1
      local.get $p2
      call $__memcpy
      drop
    end)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__set_long_pointer_char*_ (type $t3) (param $p0 i32) (param $p1 i32)
    local.get $p0
    local.get $p1
    i32.store)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__set_long_cap_unsigned_long_ (type $t3) (param $p0 i32) (param $p1 i32)
    local.get $p0
    local.get $p1
    i32.const -2147483648
    i32.or
    i32.store offset=8)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__set_long_size_unsigned_long_ (type $t3) (param $p0 i32) (param $p1 i32)
    local.get $p0
    local.get $p1
    i32.store offset=4)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__throw_length_error___const (type $t5)
    global.get $__memory_base
    i32.const 86
    i32.add
    call $std::__2::__throw_length_error_char_const*_
    unreachable)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__set_short_size_unsigned_long_ (type $t3) (param $p0 i32) (param $p1 i32)
    local.get $p0
    local.get $p1
    i32.store8 offset=11)
  (func $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::~basic_string__ (type $t1) (param $p0 i32)
    (local $l1 i32)
    local.get $p0
    call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__is_long___const
    if $I0
      local.get $p0
      i32.load
      local.set $l1
      local.get $p0
      call $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__get_long_cap___const
      drop
      local.get $l1
      call $free
    end)
  (func $is_equal_std::type_info_const*__std::type_info_const*__bool_ (type $t9) (param $p0 i32) (param $p1 i32) (param $p2 i32) (result i32)
    (local $l3 i32)
    local.get $p2
    i32.eqz
    if $I0
      local.get $p0
      i32.load offset=4
      local.get $p1
      i32.load offset=4
      i32.eq
      return
    end
    local.get $p0
    local.get $p1
    i32.eq
    if $I1
      i32.const 1
      return
    end
    block $B2
      local.get $p0
      i32.load offset=4
      local.tee $p2
      i32.load8_u
      local.tee $p0
      i32.eqz
      local.get $p0
      local.get $p1
      i32.load offset=4
      local.tee $p1
      i32.load8_u
      local.tee $l3
      i32.ne
      i32.or
      br_if $B2
      loop $L3
        local.get $p1
        i32.load8_u offset=1
        local.set $l3
        local.get $p2
        i32.load8_u offset=1
        local.tee $p0
        i32.eqz
        br_if $B2
        local.get $p1
        i32.const 1
        i32.add
        local.set $p1
        local.get $p2
        i32.const 1
        i32.add
        local.set $p2
        local.get $p0
        local.get $l3
        i32.eq
        br_if $L3
      end
    end
    local.get $p0
    local.get $l3
    i32.eq)
  (func $__cxxabiv1::__class_type_info::can_catch___cxxabiv1::__shim_type_info_const*__void*&__const (type $t9) (param $p0 i32) (param $p1 i32) (param $p2 i32) (result i32)
    (local $l3 i32) (local $l4 i32)
    global.get $__stack_pointer
    i32.const -64
    i32.add
    local.tee $l3
    global.set $__stack_pointer
    block $B0 (result i32)
      i32.const 1
      local.get $p0
      local.get $p1
      i32.const 0
      call $is_equal_std::type_info_const*__std::type_info_const*__bool_
      br_if $B0
      drop
      i32.const 0
      local.get $p1
      i32.eqz
      br_if $B0
      drop
      i32.const 0
      local.get $p1
      global.get $GOT.data.internal.typeinfo_for___cxxabiv1::__shim_type_info
      global.get $GOT.data.internal.typeinfo_for___cxxabiv1::__class_type_info
      call $__dynamic_cast
      local.tee $p1
      i32.eqz
      br_if $B0
      drop
      local.get $l3
      i32.const 8
      i32.add
      local.tee $l4
      i32.const 4
      i32.or
      i32.const 52
      call $memset
      drop
      local.get $l3
      i32.const 1
      i32.store offset=56
      local.get $l3
      i32.const -1
      i32.store offset=20
      local.get $l3
      local.get $p0
      i32.store offset=16
      local.get $l3
      local.get $p1
      i32.store offset=8
      local.get $p1
      local.get $l4
      local.get $p2
      i32.load
      i32.const 1
      local.get $p1
      i32.load
      i32.load offset=28
      call_indirect $env.__indirect_function_table (type $t6)
      local.get $l3
      i32.load offset=32
      local.tee $p0
      i32.const 1
      i32.eq
      if $I1
        local.get $p2
        local.get $l3
        i32.load offset=24
        i32.store
      end
      local.get $p0
      i32.const 1
      i32.eq
    end
    local.set $p0
    local.get $l3
    i32.const -64
    i32.sub
    global.set $__stack_pointer
    local.get $p0)
  (func $__dynamic_cast (type $t9) (param $p0 i32) (param $p1 i32) (param $p2 i32) (result i32)
    (local $l3 i32) (local $l4 i32) (local $l5 i32)
    global.get $__stack_pointer
    i32.const -64
    i32.add
    local.tee $l3
    global.set $__stack_pointer
    local.get $p0
    i32.load
    local.tee $l5
    i32.const 4
    i32.sub
    i32.load
    local.set $l4
    local.get $l5
    i32.const 8
    i32.sub
    i32.load
    local.set $l5
    local.get $l3
    i64.const 0
    i64.store offset=32
    local.get $l3
    i64.const 0
    i64.store offset=40
    local.get $l3
    i64.const 0
    i64.store offset=48
    local.get $l3
    i64.const 0
    i64.store offset=55 align=1
    local.get $l3
    i64.const 0
    i64.store offset=24
    local.get $l3
    i32.const 0
    i32.store offset=20
    local.get $l3
    local.get $p1
    i32.store offset=16
    local.get $l3
    local.get $p0
    i32.store offset=12
    local.get $l3
    local.get $p2
    i32.store offset=8
    local.get $p0
    local.get $l5
    i32.add
    local.set $p0
    i32.const 0
    local.set $p1
    block $B0
      local.get $l4
      local.get $p2
      i32.const 0
      call $is_equal_std::type_info_const*__std::type_info_const*__bool_
      if $I1
        local.get $l3
        i32.const 1
        i32.store offset=56
        local.get $l4
        local.get $l3
        i32.const 8
        i32.add
        local.get $p0
        local.get $p0
        i32.const 1
        i32.const 0
        local.get $l4
        i32.load
        i32.load offset=20
        call_indirect $env.__indirect_function_table (type $t7)
        local.get $p0
        i32.const 0
        local.get $l3
        i32.load offset=32
        i32.const 1
        i32.eq
        select
        local.set $p1
        br $B0
      end
      local.get $l4
      local.get $l3
      i32.const 8
      i32.add
      local.get $p0
      i32.const 1
      i32.const 0
      local.get $l4
      i32.load
      i32.load offset=24
      call_indirect $env.__indirect_function_table (type $t8)
      block $B2
        block $B3
          local.get $l3
          i32.load offset=44
          br_table $B3 $B2 $B0
        end
        local.get $l3
        i32.load offset=28
        i32.const 0
        local.get $l3
        i32.load offset=40
        i32.const 1
        i32.eq
        select
        i32.const 0
        local.get $l3
        i32.load offset=36
        i32.const 1
        i32.eq
        select
        i32.const 0
        local.get $l3
        i32.load offset=48
        i32.const 1
        i32.eq
        select
        local.set $p1
        br $B0
      end
      local.get $l3
      i32.load offset=32
      i32.const 1
      i32.ne
      if $I4
        local.get $l3
        i32.load offset=48
        br_if $B0
        local.get $l3
        i32.load offset=36
        i32.const 1
        i32.ne
        br_if $B0
        local.get $l3
        i32.load offset=40
        i32.const 1
        i32.ne
        br_if $B0
      end
      local.get $l3
      i32.load offset=24
      local.set $p1
    end
    local.get $l3
    i32.const -64
    i32.sub
    global.set $__stack_pointer
    local.get $p1)
  (func $__cxxabiv1::__class_type_info::process_found_base_class___cxxabiv1::__dynamic_cast_info*__void*__int__const (type $t4) (param $p0 i32) (param $p1 i32) (param $p2 i32)
    (local $l3 i32)
    local.get $p0
    i32.load offset=16
    local.tee $l3
    i32.eqz
    if $I0
      local.get $p0
      i32.const 1
      i32.store offset=36
      local.get $p0
      local.get $p2
      i32.store offset=24
      local.get $p0
      local.get $p1
      i32.store offset=16
      return
    end
    block $B1
      local.get $p1
      local.get $l3
      i32.eq
      if $I2
        local.get $p0
        i32.load offset=24
        i32.const 2
        i32.ne
        br_if $B1
        local.get $p0
        local.get $p2
        i32.store offset=24
        return
      end
      local.get $p0
      i32.const 1
      i32.store8 offset=54
      local.get $p0
      i32.const 2
      i32.store offset=24
      local.get $p0
      local.get $p0
      i32.load offset=36
      i32.const 1
      i32.add
      i32.store offset=36
    end)
  (func $__cxxabiv1::__class_type_info::has_unambiguous_public_base___cxxabiv1::__dynamic_cast_info*__void*__int__const (type $t6) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32)
    local.get $p0
    local.get $p1
    i32.load offset=8
    i32.const 0
    call $is_equal_std::type_info_const*__std::type_info_const*__bool_
    if $I0
      local.get $p1
      local.get $p2
      local.get $p3
      call $__cxxabiv1::__class_type_info::process_found_base_class___cxxabiv1::__dynamic_cast_info*__void*__int__const
    end)
  (func $__cxxabiv1::__si_class_type_info::has_unambiguous_public_base___cxxabiv1::__dynamic_cast_info*__void*__int__const (type $t6) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32)
    local.get $p0
    local.get $p1
    i32.load offset=8
    i32.const 0
    call $is_equal_std::type_info_const*__std::type_info_const*__bool_
    if $I0
      local.get $p1
      local.get $p2
      local.get $p3
      call $__cxxabiv1::__class_type_info::process_found_base_class___cxxabiv1::__dynamic_cast_info*__void*__int__const
      return
    end
    local.get $p0
    i32.load offset=8
    local.tee $p0
    local.get $p1
    local.get $p2
    local.get $p3
    local.get $p0
    i32.load
    i32.load offset=28
    call_indirect $env.__indirect_function_table (type $t6))
  (func $__cxxabiv1::__base_class_type_info::has_unambiguous_public_base___cxxabiv1::__dynamic_cast_info*__void*__int__const (type $t6) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32)
    (local $l4 i32) (local $l5 i32)
    local.get $p0
    i32.load offset=4
    local.set $l4
    block $B0 (result i32)
      i32.const 0
      local.get $p2
      i32.eqz
      br_if $B0
      drop
      local.get $l4
      i32.const 8
      i32.shr_s
      local.tee $l5
      local.get $l4
      i32.const 1
      i32.and
      i32.eqz
      br_if $B0
      drop
      local.get $p2
      i32.load
      local.get $l5
      call $update_offset_to_base_char_const*__long_
    end
    local.set $l5
    local.get $p0
    i32.load
    local.tee $p0
    local.get $p1
    local.get $p2
    local.get $l5
    i32.add
    local.get $p3
    i32.const 2
    local.get $l4
    i32.const 2
    i32.and
    select
    local.get $p0
    i32.load
    i32.load offset=28
    call_indirect $env.__indirect_function_table (type $t6))
  (func $update_offset_to_base_char_const*__long_ (type $t2) (param $p0 i32) (param $p1 i32) (result i32)
    local.get $p0
    local.get $p1
    i32.add
    i32.load)
  (func $__cxxabiv1::__vmi_class_type_info::has_unambiguous_public_base___cxxabiv1::__dynamic_cast_info*__void*__int__const (type $t6) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32)
    (local $l4 i32) (local $l5 i32)
    local.get $p0
    local.get $p1
    i32.load offset=8
    i32.const 0
    call $is_equal_std::type_info_const*__std::type_info_const*__bool_
    if $I0
      local.get $p1
      local.get $p2
      local.get $p3
      call $__cxxabiv1::__class_type_info::process_found_base_class___cxxabiv1::__dynamic_cast_info*__void*__int__const
      return
    end
    local.get $p0
    i32.load offset=12
    local.set $l4
    local.get $p0
    i32.const 16
    i32.add
    local.tee $l5
    local.get $p1
    local.get $p2
    local.get $p3
    call $__cxxabiv1::__base_class_type_info::has_unambiguous_public_base___cxxabiv1::__dynamic_cast_info*__void*__int__const
    block $B1
      local.get $p0
      i32.const 24
      i32.add
      local.tee $p0
      local.get $l5
      local.get $l4
      i32.const 3
      i32.shl
      i32.add
      local.tee $l4
      i32.ge_u
      br_if $B1
      loop $L2
        local.get $p0
        local.get $p1
        local.get $p2
        local.get $p3
        call $__cxxabiv1::__base_class_type_info::has_unambiguous_public_base___cxxabiv1::__dynamic_cast_info*__void*__int__const
        local.get $p1
        i32.load8_u offset=54
        br_if $B1
        local.get $p0
        i32.const 8
        i32.add
        local.tee $p0
        local.get $l4
        i32.lt_u
        br_if $L2
      end
    end)
  (func $__cxxabiv1::__class_type_info::process_static_type_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__const (type $t6) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32)
    local.get $p0
    i32.const 1
    i32.store8 offset=53
    block $B0
      local.get $p0
      i32.load offset=4
      local.get $p2
      i32.ne
      br_if $B0
      local.get $p0
      i32.const 1
      i32.store8 offset=52
      block $B1
        local.get $p0
        i32.load offset=16
        local.tee $p2
        i32.eqz
        if $I2
          local.get $p0
          i32.const 1
          i32.store offset=36
          local.get $p0
          local.get $p3
          i32.store offset=24
          local.get $p0
          local.get $p1
          i32.store offset=16
          local.get $p3
          i32.const 1
          i32.ne
          br_if $B0
          local.get $p0
          i32.load offset=48
          i32.const 1
          i32.eq
          br_if $B1
          br $B0
        end
        local.get $p1
        local.get $p2
        i32.eq
        if $I3
          local.get $p0
          i32.load offset=24
          local.tee $p2
          i32.const 2
          i32.eq
          if $I4
            local.get $p0
            local.get $p3
            i32.store offset=24
            local.get $p3
            local.set $p2
          end
          local.get $p0
          i32.load offset=48
          i32.const 1
          i32.ne
          br_if $B0
          local.get $p2
          i32.const 1
          i32.eq
          br_if $B1
          br $B0
        end
        local.get $p0
        local.get $p0
        i32.load offset=36
        i32.const 1
        i32.add
        i32.store offset=36
      end
      local.get $p0
      i32.const 1
      i32.store8 offset=54
    end)
  (func $__cxxabiv1::__class_type_info::process_static_type_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__const (type $t4) (param $p0 i32) (param $p1 i32) (param $p2 i32)
    block $B0
      local.get $p0
      i32.load offset=4
      local.get $p1
      i32.ne
      br_if $B0
      local.get $p0
      i32.load offset=28
      i32.const 1
      i32.eq
      br_if $B0
      local.get $p0
      local.get $p2
      i32.store offset=28
    end)
  (func $__cxxabiv1::__vmi_class_type_info::search_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__bool__const (type $t8) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (param $p4 i32)
    (local $l5 i32) (local $l6 i32) (local $l7 i32)
    local.get $p0
    local.get $p1
    i32.load offset=8
    local.get $p4
    call $is_equal_std::type_info_const*__std::type_info_const*__bool_
    if $I0
      local.get $p1
      local.get $p2
      local.get $p3
      call $__cxxabiv1::__class_type_info::process_static_type_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__const
      return
    end
    block $B1
      local.get $p0
      local.get $p1
      i32.load
      local.get $p4
      call $is_equal_std::type_info_const*__std::type_info_const*__bool_
      if $I2
        block $B3
          local.get $p2
          local.get $p1
          i32.load offset=16
          i32.ne
          if $I4
            local.get $p1
            i32.load offset=20
            local.get $p2
            i32.ne
            br_if $B3
          end
          local.get $p3
          i32.const 1
          i32.ne
          br_if $B1
          local.get $p1
          i32.const 1
          i32.store offset=32
          return
        end
        local.get $p1
        local.get $p3
        i32.store offset=32
        local.get $p1
        i32.load offset=44
        i32.const 4
        i32.ne
        if $I5
          local.get $p0
          i32.const 16
          i32.add
          local.tee $l5
          local.get $p0
          i32.load offset=12
          i32.const 3
          i32.shl
          i32.add
          local.set $l7
          i32.const 0
          local.set $p3
          local.get $p1
          block $B6 (result i32)
            block $B7
              loop $L8
                block $B9
                  local.get $l5
                  local.get $l7
                  i32.ge_u
                  br_if $B9
                  local.get $p1
                  i32.const 0
                  i32.store16 offset=52
                  local.get $l5
                  local.get $p1
                  local.get $p2
                  local.get $p2
                  i32.const 1
                  local.get $p4
                  call $__cxxabiv1::__base_class_type_info::search_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__bool__const
                  local.get $p1
                  i32.load8_u offset=54
                  br_if $B9
                  block $B10
                    local.get $p1
                    i32.load8_u offset=53
                    i32.eqz
                    br_if $B10
                    local.get $p1
                    i32.load8_u offset=52
                    if $I11
                      i32.const 1
                      local.set $p3
                      local.get $p1
                      i32.load offset=24
                      i32.const 1
                      i32.eq
                      br_if $B7
                      i32.const 1
                      local.set $l6
                      local.get $p0
                      i32.load8_u offset=8
                      i32.const 2
                      i32.and
                      br_if $B10
                      br $B7
                    end
                    i32.const 1
                    local.set $l6
                    local.get $p0
                    i32.load8_u offset=8
                    i32.const 1
                    i32.and
                    i32.eqz
                    br_if $B7
                  end
                  local.get $l5
                  i32.const 8
                  i32.add
                  local.set $l5
                  br $L8
                end
              end
              i32.const 4
              local.get $l6
              i32.eqz
              br_if $B6
              drop
            end
            i32.const 3
          end
          i32.store offset=44
          local.get $p3
          i32.const 1
          i32.and
          br_if $B1
        end
        local.get $p1
        local.get $p2
        i32.store offset=20
        local.get $p1
        local.get $p1
        i32.load offset=40
        i32.const 1
        i32.add
        i32.store offset=40
        local.get $p1
        i32.load offset=36
        i32.const 1
        i32.ne
        br_if $B1
        local.get $p1
        i32.load offset=24
        i32.const 2
        i32.ne
        br_if $B1
        local.get $p1
        i32.const 1
        i32.store8 offset=54
        return
      end
      local.get $p0
      i32.load offset=12
      local.set $l6
      local.get $p0
      i32.const 16
      i32.add
      local.tee $l7
      local.get $p1
      local.get $p2
      local.get $p3
      local.get $p4
      call $__cxxabiv1::__base_class_type_info::search_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__bool__const
      local.get $p0
      i32.const 24
      i32.add
      local.tee $l5
      local.get $l7
      local.get $l6
      i32.const 3
      i32.shl
      i32.add
      local.tee $l6
      i32.ge_u
      br_if $B1
      block $B12
        local.get $p0
        i32.load offset=8
        local.tee $p0
        i32.const 2
        i32.and
        i32.eqz
        if $I13
          local.get $p1
          i32.load offset=36
          i32.const 1
          i32.ne
          br_if $B12
        end
        loop $L14
          local.get $p1
          i32.load8_u offset=54
          br_if $B1
          local.get $l5
          local.get $p1
          local.get $p2
          local.get $p3
          local.get $p4
          call $__cxxabiv1::__base_class_type_info::search_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__bool__const
          local.get $l5
          i32.const 8
          i32.add
          local.tee $l5
          local.get $l6
          i32.lt_u
          br_if $L14
        end
        br $B1
      end
      local.get $p0
      i32.const 1
      i32.and
      i32.eqz
      if $I15
        loop $L16
          local.get $p1
          i32.load8_u offset=54
          br_if $B1
          local.get $p1
          i32.load offset=36
          i32.const 1
          i32.eq
          br_if $B1
          local.get $l5
          local.get $p1
          local.get $p2
          local.get $p3
          local.get $p4
          call $__cxxabiv1::__base_class_type_info::search_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__bool__const
          local.get $l5
          i32.const 8
          i32.add
          local.tee $l5
          local.get $l6
          i32.lt_u
          br_if $L16
          br $B1
        end
        unreachable
      end
      loop $L17
        local.get $p1
        i32.load8_u offset=54
        br_if $B1
        local.get $p1
        i32.load offset=36
        i32.const 1
        i32.eq
        if $I18
          local.get $p1
          i32.load offset=24
          i32.const 1
          i32.eq
          br_if $B1
        end
        local.get $l5
        local.get $p1
        local.get $p2
        local.get $p3
        local.get $p4
        call $__cxxabiv1::__base_class_type_info::search_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__bool__const
        local.get $l5
        i32.const 8
        i32.add
        local.tee $l5
        local.get $l6
        i32.lt_u
        br_if $L17
      end
    end)
  (func $__cxxabiv1::__base_class_type_info::search_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__bool__const (type $t7) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (param $p4 i32) (param $p5 i32)
    (local $l6 i32) (local $l7 i32)
    local.get $p0
    i32.load offset=4
    local.tee $l7
    i32.const 8
    i32.shr_s
    local.set $l6
    local.get $l7
    i32.const 1
    i32.and
    if $I0
      local.get $p3
      i32.load
      local.get $l6
      call $update_offset_to_base_char_const*__long_
      local.set $l6
    end
    local.get $p0
    i32.load
    local.tee $p0
    local.get $p1
    local.get $p2
    local.get $p3
    local.get $l6
    i32.add
    local.get $p4
    i32.const 2
    local.get $l7
    i32.const 2
    i32.and
    select
    local.get $p5
    local.get $p0
    i32.load
    i32.load offset=20
    call_indirect $env.__indirect_function_table (type $t7))
  (func $__cxxabiv1::__base_class_type_info::search_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__bool__const (type $t8) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (param $p4 i32)
    (local $l5 i32) (local $l6 i32)
    local.get $p0
    i32.load offset=4
    local.tee $l6
    i32.const 8
    i32.shr_s
    local.set $l5
    local.get $l6
    i32.const 1
    i32.and
    if $I0
      local.get $p2
      i32.load
      local.get $l5
      call $update_offset_to_base_char_const*__long_
      local.set $l5
    end
    local.get $p0
    i32.load
    local.tee $p0
    local.get $p1
    local.get $p2
    local.get $l5
    i32.add
    local.get $p3
    i32.const 2
    local.get $l6
    i32.const 2
    i32.and
    select
    local.get $p4
    local.get $p0
    i32.load
    i32.load offset=24
    call_indirect $env.__indirect_function_table (type $t8))
  (func $__cxxabiv1::__si_class_type_info::search_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__bool__const (type $t8) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (param $p4 i32)
    local.get $p0
    local.get $p1
    i32.load offset=8
    local.get $p4
    call $is_equal_std::type_info_const*__std::type_info_const*__bool_
    if $I0
      local.get $p1
      local.get $p2
      local.get $p3
      call $__cxxabiv1::__class_type_info::process_static_type_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__const
      return
    end
    block $B1
      local.get $p0
      local.get $p1
      i32.load
      local.get $p4
      call $is_equal_std::type_info_const*__std::type_info_const*__bool_
      if $I2
        block $B3
          local.get $p2
          local.get $p1
          i32.load offset=16
          i32.ne
          if $I4
            local.get $p1
            i32.load offset=20
            local.get $p2
            i32.ne
            br_if $B3
          end
          local.get $p3
          i32.const 1
          i32.ne
          br_if $B1
          local.get $p1
          i32.const 1
          i32.store offset=32
          return
        end
        local.get $p1
        local.get $p3
        i32.store offset=32
        block $B5
          local.get $p1
          i32.load offset=44
          i32.const 4
          i32.eq
          br_if $B5
          local.get $p1
          i32.const 0
          i32.store16 offset=52
          local.get $p0
          i32.load offset=8
          local.tee $p0
          local.get $p1
          local.get $p2
          local.get $p2
          i32.const 1
          local.get $p4
          local.get $p0
          i32.load
          i32.load offset=20
          call_indirect $env.__indirect_function_table (type $t7)
          local.get $p1
          i32.load8_u offset=53
          if $I6
            local.get $p1
            i32.const 3
            i32.store offset=44
            local.get $p1
            i32.load8_u offset=52
            i32.eqz
            br_if $B5
            br $B1
          end
          local.get $p1
          i32.const 4
          i32.store offset=44
        end
        local.get $p1
        local.get $p2
        i32.store offset=20
        local.get $p1
        local.get $p1
        i32.load offset=40
        i32.const 1
        i32.add
        i32.store offset=40
        local.get $p1
        i32.load offset=36
        i32.const 1
        i32.ne
        br_if $B1
        local.get $p1
        i32.load offset=24
        i32.const 2
        i32.ne
        br_if $B1
        local.get $p1
        i32.const 1
        i32.store8 offset=54
        return
      end
      local.get $p0
      i32.load offset=8
      local.tee $p0
      local.get $p1
      local.get $p2
      local.get $p3
      local.get $p4
      local.get $p0
      i32.load
      i32.load offset=24
      call_indirect $env.__indirect_function_table (type $t8)
    end)
  (func $__cxxabiv1::__class_type_info::search_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__bool__const (type $t8) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (param $p4 i32)
    local.get $p0
    local.get $p1
    i32.load offset=8
    local.get $p4
    call $is_equal_std::type_info_const*__std::type_info_const*__bool_
    if $I0
      local.get $p1
      local.get $p2
      local.get $p3
      call $__cxxabiv1::__class_type_info::process_static_type_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__const
      return
    end
    block $B1
      local.get $p0
      local.get $p1
      i32.load
      local.get $p4
      call $is_equal_std::type_info_const*__std::type_info_const*__bool_
      i32.eqz
      br_if $B1
      block $B2
        local.get $p2
        local.get $p1
        i32.load offset=16
        i32.ne
        if $I3
          local.get $p1
          i32.load offset=20
          local.get $p2
          i32.ne
          br_if $B2
        end
        local.get $p3
        i32.const 1
        i32.ne
        br_if $B1
        local.get $p1
        i32.const 1
        i32.store offset=32
        return
      end
      local.get $p1
      local.get $p2
      i32.store offset=20
      local.get $p1
      local.get $p3
      i32.store offset=32
      local.get $p1
      local.get $p1
      i32.load offset=40
      i32.const 1
      i32.add
      i32.store offset=40
      block $B4
        local.get $p1
        i32.load offset=36
        i32.const 1
        i32.ne
        br_if $B4
        local.get $p1
        i32.load offset=24
        i32.const 2
        i32.ne
        br_if $B4
        local.get $p1
        i32.const 1
        i32.store8 offset=54
      end
      local.get $p1
      i32.const 4
      i32.store offset=44
    end)
  (func $__cxxabiv1::__vmi_class_type_info::search_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__bool__const (type $t7) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (param $p4 i32) (param $p5 i32)
    (local $l6 i32) (local $l7 i32) (local $l8 i32) (local $l9 i32) (local $l10 i32) (local $l11 i32) (local $l12 i32)
    local.get $p0
    local.get $p1
    i32.load offset=8
    local.get $p5
    call $is_equal_std::type_info_const*__std::type_info_const*__bool_
    if $I0
      local.get $p1
      local.get $p2
      local.get $p3
      local.get $p4
      call $__cxxabiv1::__class_type_info::process_static_type_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__const
      return
    end
    local.get $p1
    i32.load8_u offset=53
    local.set $l6
    local.get $p0
    i32.load offset=12
    local.set $l8
    local.get $p1
    i32.const 0
    i32.store8 offset=53
    local.get $p1
    i32.load8_u offset=52
    local.set $l7
    local.get $p1
    i32.const 0
    i32.store8 offset=52
    local.get $p0
    i32.const 16
    i32.add
    local.tee $l12
    local.get $p1
    local.get $p2
    local.get $p3
    local.get $p4
    local.get $p5
    call $__cxxabiv1::__base_class_type_info::search_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__bool__const
    local.get $l6
    local.get $p1
    i32.load8_u offset=53
    local.tee $l10
    i32.or
    local.set $l6
    local.get $l7
    local.get $p1
    i32.load8_u offset=52
    local.tee $l11
    i32.or
    local.set $l7
    block $B1
      local.get $p0
      i32.const 24
      i32.add
      local.tee $l9
      local.get $l12
      local.get $l8
      i32.const 3
      i32.shl
      i32.add
      local.tee $l8
      i32.ge_u
      br_if $B1
      loop $L2
        local.get $l7
        i32.const 1
        i32.and
        local.set $l7
        local.get $l6
        i32.const 1
        i32.and
        local.set $l6
        local.get $p1
        i32.load8_u offset=54
        br_if $B1
        block $B3
          local.get $l11
          if $I4
            local.get $p1
            i32.load offset=24
            i32.const 1
            i32.eq
            br_if $B1
            local.get $p0
            i32.load8_u offset=8
            i32.const 2
            i32.and
            br_if $B3
            br $B1
          end
          local.get $l10
          i32.eqz
          br_if $B3
          local.get $p0
          i32.load8_u offset=8
          i32.const 1
          i32.and
          i32.eqz
          br_if $B1
        end
        local.get $p1
        i32.const 0
        i32.store16 offset=52
        local.get $l9
        local.get $p1
        local.get $p2
        local.get $p3
        local.get $p4
        local.get $p5
        call $__cxxabiv1::__base_class_type_info::search_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__bool__const
        local.get $p1
        i32.load8_u offset=53
        local.tee $l10
        local.get $l6
        i32.or
        local.set $l6
        local.get $p1
        i32.load8_u offset=52
        local.tee $l11
        local.get $l7
        i32.or
        local.set $l7
        local.get $l9
        i32.const 8
        i32.add
        local.tee $l9
        local.get $l8
        i32.lt_u
        br_if $L2
      end
    end
    local.get $p1
    local.get $l6
    i32.const 255
    i32.and
    i32.const 0
    i32.ne
    i32.store8 offset=53
    local.get $p1
    local.get $l7
    i32.const 255
    i32.and
    i32.const 0
    i32.ne
    i32.store8 offset=52)
  (func $__cxxabiv1::__si_class_type_info::search_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__bool__const (type $t7) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (param $p4 i32) (param $p5 i32)
    local.get $p0
    local.get $p1
    i32.load offset=8
    local.get $p5
    call $is_equal_std::type_info_const*__std::type_info_const*__bool_
    if $I0
      local.get $p1
      local.get $p2
      local.get $p3
      local.get $p4
      call $__cxxabiv1::__class_type_info::process_static_type_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__const
      return
    end
    local.get $p0
    i32.load offset=8
    local.tee $p0
    local.get $p1
    local.get $p2
    local.get $p3
    local.get $p4
    local.get $p5
    local.get $p0
    i32.load
    i32.load offset=20
    call_indirect $env.__indirect_function_table (type $t7))
  (func $__cxxabiv1::__class_type_info::search_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__bool__const (type $t7) (param $p0 i32) (param $p1 i32) (param $p2 i32) (param $p3 i32) (param $p4 i32) (param $p5 i32)
    local.get $p0
    local.get $p1
    i32.load offset=8
    local.get $p5
    call $is_equal_std::type_info_const*__std::type_info_const*__bool_
    if $I0
      local.get $p1
      local.get $p2
      local.get $p3
      local.get $p4
      call $__cxxabiv1::__class_type_info::process_static_type_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__const
    end)
  (func $__cxa_is_pointer_type (type $t0) (param $p0 i32) (result i32)
    local.get $p0
    i32.eqz
    if $I0
      i32.const 0
      return
    end
    local.get $p0
    global.get $GOT.data.internal.typeinfo_for___cxxabiv1::__shim_type_info
    global.get $GOT.data.internal.typeinfo_for___cxxabiv1::__pointer_type_info
    call $__dynamic_cast
    i32.const 0
    i32.ne)
  (func $std::exception::what___const (type $t0) (param $p0 i32) (result i32)
    global.get $__memory_base
    i32.const 45
    i32.add)
  (func $std::bad_alloc::what___const (type $t0) (param $p0 i32) (result i32)
    global.get $__memory_base
    i32.const 99
    i32.add)
  (func $std::bad_array_new_length::what___const (type $t0) (param $p0 i32) (result i32)
    global.get $__memory_base
    i32.const 65
    i32.add)
  (func $std::logic_error::~logic_error__ (type $t0) (param $p0 i32) (result i32)
    local.get $p0
    global.get $GOT.data.internal.vtable_for_std::logic_error
    i32.const 8
    i32.add
    i32.store
    local.get $p0
    i32.const 4
    i32.add
    call $std::__2::__libcpp_refstring::~__libcpp_refstring__
    local.get $p0)
  (func $std::__2::__libcpp_refstring::~__libcpp_refstring__ (type $t1) (param $p0 i32)
    local.get $p0
    i32.load
    i32.const 12
    i32.sub
    local.tee $p0
    i32.const 8
    i32.add
    call $long_std::__2::__libcpp_atomic_refcount_decrement<long>_long&_
    i32.const 0
    i32.lt_s
    if $I0
      local.get $p0
      call $free
    end)
  (func $std::logic_error::~logic_error__.1 (type $t1) (param $p0 i32)
    local.get $p0
    call $std::logic_error::~logic_error__
    drop
    local.get $p0
    call $free)
  (func $std::logic_error::what___const (type $t0) (param $p0 i32) (result i32)
    local.get $p0
    i32.load offset=4)
  (func $std::runtime_error::~runtime_error__ (type $t0) (param $p0 i32) (result i32)
    local.get $p0
    global.get $GOT.data.internal.vtable_for_std::runtime_error
    i32.const 8
    i32.add
    i32.store
    local.get $p0
    i32.const 4
    i32.add
    call $std::__2::__libcpp_refstring::~__libcpp_refstring__
    local.get $p0)
  (func $std::runtime_error::~runtime_error__.1 (type $t1) (param $p0 i32)
    local.get $p0
    call $std::runtime_error::~runtime_error__
    drop
    local.get $p0
    call $free)
  (func $stackSave (type $t10) (result i32)
    global.get $__stack_pointer)
  (func $stackRestore (type $t1) (param $p0 i32)
    local.get $p0
    global.set $__stack_pointer)
  (func $stackAlloc (type $t0) (param $p0 i32) (result i32)
    global.get $__stack_pointer
    local.get $p0
    i32.sub
    i32.const -16
    i32.and
    local.tee $p0
    global.set $__stack_pointer
    local.get $p0)
  (func $setThrew (type $t3) (param $p0 i32) (param $p1 i32)
    (local $l2 i32)
    global.get $GOT.data.internal.__THREW__
    local.tee $l2
    i32.load
    i32.eqz
    if $I0
      local.get $l2
      local.get $p0
      i32.store
      global.get $GOT.data.internal.__threwValue
      local.get $p1
      i32.store
    end)
  (global $GOT.func.internal.std::runtime_error::~runtime_error__ (mut i32) (i32.const 0))
  (global $GOT.func.internal.std::length_error::~length_error__ (mut i32) (i32.const 1))
  (global $GOT.data.internal.typeinfo_for_std::length_error (mut i32) (i32.const 1960))
  (global $GOT.data.internal.vtable_for_std::length_error (mut i32) (i32.const 1940))
  (global $GOT.func.internal.std::bad_array_new_length::~bad_array_new_length__ (mut i32) (i32.const 2))
  (global $GOT.data.internal.typeinfo_for_std::bad_array_new_length (mut i32) (i32.const 1876))
  (global $GOT.data.internal.vtable_for_std::exception (mut i32) (i32.const 1836))
  (global $GOT.data.internal.vtable_for_std::logic_error (mut i32) (i32.const 1888))
  (global $GOT.data.internal.vtable_for_std::runtime_error (mut i32) (i32.const 1908))
  (global $GOT.data.internal.__cxa_new_handler (mut i32) (i32.const 2016))
  (global $GOT.data.internal.typeinfo_for___cxxabiv1::__class_type_info (mut i32) (i32.const 1616))
  (global $GOT.data.internal.typeinfo_for___cxxabiv1::__shim_type_info (mut i32) (i32.const 1604))
  (global $GOT.data.internal.typeinfo_for___cxxabiv1::__pointer_type_info (mut i32) (i32.const 1640))
  (global $GOT.data.internal.vtable_for_std::bad_alloc (mut i32) (i32.const 1796))
  (global $GOT.data.internal.vtable_for_std::bad_array_new_length (mut i32) (i32.const 1816))
  (global $GOT.data.internal.__THREW__ (mut i32) (i32.const 2020))
  (global $GOT.data.internal.__threwValue (mut i32) (i32.const 2024))
  (export "__wasm_apply_data_relocs" (func $__wasm_apply_data_relocs))
  (export "Contract_chsimu_Token_6_TransactionCallEntry" (func $Contract_chsimu_Token_6_TransactionCallEntry))
  (export "Contract_chsimu_Token_6_ContractCallEntry" (func $Contract_chsimu_Token_6_ContractCallEntry))
  (export "Contract_chsimu_Token_6_InitTables" (func $__wasm_call_ctors))
  (export "Contract_chsimu_Token_6_CreateInstance" (func $Contract_chsimu_Token_6_CreateInstance))
  (export "Contract_chsimu_Token_6_DestroyInstance" (func $Contract_chsimu_Token_6_DestroyInstance))
  (export "Contract_chsimu_Token_6_MapContractContextToInstance" (func $Contract_chsimu_Token_6_MapContractContextToInstance))
  (export "Contract_chsimu_Token_6_GetContractContextSerializeSize" (func $Contract_chsimu_Token_6_GetContractContextSerializeSize))
  (export "Contract_chsimu_Token_6_SerializeOutContractContext" (func $Contract_chsimu_Token_6_SerializeOutContractContext))
  (export "Contract_chsimu_Token_6_InitGasTable" (func $Contract_chsimu_Token_6_InitGasTable))
  (export "Contract_chsimu_Token_6_GetRemainingGas" (func $Contract_chsimu_Token_6_GetRemainingGas))
  (export "Contract_chsimu_Token_6_SetRemainingGas" (func $Contract_chsimu_Token_6_SetRemainingGas))
  (export "Contract_chsimu_Token_6_CommitJournaledStates" (func $Contract_chsimu_Token_6_GetContractContextSerializeSize))
  (export "_initialize" (func $__wasm_call_ctors))
  (export "__errno_location" (func $__errno_location))
  (export "setThrew" (func $setThrew))
  (export "stackSave" (func $stackSave))
  (export "stackRestore" (func $stackRestore))
  (export "stackAlloc" (func $stackAlloc))
  (export "__cxa_is_pointer_type" (func $__cxa_is_pointer_type))
  (start $__wasm_apply_global_relocs)
  (elem $e0 (global.get $__table_base) func $std::runtime_error::~runtime_error__ $std::logic_error::~logic_error__ $std::__2::__shared_count::~__shared_count__ $prlrt::gcl_exception::~gcl_exception__ $std::logic_error::what___const $std::__2::__shared_count::~__shared_count__ $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::~__shared_ptr_pointer__ $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::__on_zero_shared__ $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::__get_deleter_std::type_info_const&__const $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::~__shared_ptr_pointer__ $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::~__shared_ptr_pointer__ $std::__2::__shared_ptr_pointer<prlrt::string_impl*__std::__2::shared_ptr<prlrt::string_impl>::__shared_ptr_default_delete<prlrt::string_impl__prlrt::string_impl>__std::__2::allocator<prlrt::string_impl>>::__on_zero_shared__ $std::__2::__shared_ptr_pointer<prlrt::string_impl*__std::__2::shared_ptr<prlrt::string_impl>::__shared_ptr_default_delete<prlrt::string_impl__prlrt::string_impl>__std::__2::allocator<prlrt::string_impl>>::__get_deleter_std::type_info_const&__const $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::~__shared_ptr_pointer__ $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::~__shared_ptr_pointer__ $std::__2::__shared_ptr_pointer<prlrt::____array_impl<prlrt::__prlt_token>*__std::__2::shared_ptr<prlrt::____array_impl<prlrt::__prlt_token>>::__shared_ptr_default_delete<prlrt::____array_impl<prlrt::__prlt_token>__prlrt::____array_impl<prlrt::__prlt_token>>__std::__2::allocator<prlrt::____array_impl<prlrt::__prlt_token>>>::__on_zero_shared__ $std::__2::__shared_ptr_pointer<prlrt::____array_impl<prlrt::__prlt_token>*__std::__2::shared_ptr<prlrt::____array_impl<prlrt::__prlt_token>>::__shared_ptr_default_delete<prlrt::____array_impl<prlrt::__prlt_token>__prlrt::____array_impl<prlrt::__prlt_token>>__std::__2::allocator<prlrt::____array_impl<prlrt::__prlt_token>>>::__get_deleter_std::type_info_const&__const $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::~__shared_ptr_pointer__ $__wasm_call_ctors $std::__2::__shared_count::~__shared_count__ $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::~__shared_ptr_pointer__ $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__invalidate_all_iterators__ $std::__2::basic_string<char__std::__2::char_traits<char>__std::__2::allocator<char>>::__invalidate_all_iterators__ $__cxxabiv1::__class_type_info::can_catch___cxxabiv1::__shim_type_info_const*__void*&__const $__cxxabiv1::__class_type_info::search_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__bool__const $__cxxabiv1::__class_type_info::search_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__bool__const $__cxxabiv1::__class_type_info::has_unambiguous_public_base___cxxabiv1::__dynamic_cast_info*__void*__int__const $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::~__shared_ptr_pointer__ $__cxxabiv1::__si_class_type_info::search_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__bool__const $__cxxabiv1::__si_class_type_info::search_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__bool__const $__cxxabiv1::__si_class_type_info::has_unambiguous_public_base___cxxabiv1::__dynamic_cast_info*__void*__int__const $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::~__shared_ptr_pointer__ $__cxxabiv1::__vmi_class_type_info::search_above_dst___cxxabiv1::__dynamic_cast_info*__void_const*__void_const*__int__bool__const $__cxxabiv1::__vmi_class_type_info::search_below_dst___cxxabiv1::__dynamic_cast_info*__void_const*__int__bool__const $__cxxabiv1::__vmi_class_type_info::has_unambiguous_public_base___cxxabiv1::__dynamic_cast_info*__void*__int__const $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::~__shared_ptr_pointer__ $std::bad_alloc::what___const $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::~__shared_ptr_pointer__ $std::bad_array_new_length::what___const $std::__2::__shared_ptr_pointer<prlrt::____token_impl*__std::__2::shared_ptr<prlrt::____token_impl>::__shared_ptr_default_delete<prlrt::____token_impl__prlrt::____token_impl>__std::__2::allocator<prlrt::____token_impl>>::~__shared_ptr_pointer__ $std::exception::what___const $std::logic_error::~logic_error__.1 $std::logic_error::what___const $std::runtime_error::~runtime_error__.1 $std::logic_error::~logic_error__.1)
  (data $.data (global.get $__memory_base) "test_length_overflow\00insufficient gas\00vector\00std::exception\00bool\00bad_array_new_length\00basic_string\00std::bad_alloc\00>\00>=\00<=\00!=\00<\00int256\00operator/\00operator-\00operator+\00operator*\00operator%\00string length overflow \00overflow in \00underflow in \00divide by zero in \00: \00N5prlrt13gcl_exceptionE\00NSt3__220__shared_ptr_pointerIPN5prlrt14____token_implENS_10shared_ptrIS2_E27__shared_ptr_default_deleteIS2_S2_EENS_9allocatorIS2_EEEE\00NSt3__210shared_ptrIN5prlrt14____token_implEE27__shared_ptr_default_deleteIS2_S2_EE\00NSt3__220__shared_ptr_pointerIPN5prlrt11string_implENS_10shared_ptrIS2_E27__shared_ptr_default_deleteIS2_S2_EENS_9allocatorIS2_EEEE\00NSt3__210shared_ptrIN5prlrt11string_implEE27__shared_ptr_default_deleteIS2_S2_EE\00\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\ff\7f\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\80NSt3__220__shared_ptr_pointerIPN5prlrt14____array_implINS1_12__prlt_tokenEEENS_10shared_ptrIS4_E27__shared_ptr_default_deleteIS4_S4_EENS_9allocatorIS4_EEEE\00NSt3__210shared_ptrIN5prlrt14____array_implINS1_12__prlt_tokenEEEE27__shared_ptr_default_deleteIS4_S4_EE\00NSt3__214__shared_countE\00NSt3__219__shared_weak_countE\00N10__cxxabiv116__shim_type_infoE\00N10__cxxabiv117__class_type_infoE\00N10__cxxabiv117__pbase_type_infoE\00N10__cxxabiv119__pointer_type_infoE\00N10__cxxabiv120__si_class_type_infoE\00N10__cxxabiv121__vmi_class_type_infoE\00St9exception\00St9bad_alloc\00St20bad_array_new_length\00St11logic_error\00St12length_error\00St13runtime_error\00St9type_info\00\a4\06\00\00\01\01\00\00\b4\07\00\00\00\00\00\00\8c\05\00\00\00\00\00\00\03\00\00\00\04\00\00\00\00\00\00\00\c8\05\00\00\05\00\00\00\06\00\00\00\07\00\00\00\08\00\00\00\09\00\00\00\a4\06\00\00\19\01\00\00,\06\00\00\00\00\00\00\f0\05\00\00\05\00\00\00\0a\00\00\00\0b\00\00\00\0c\00\00\00\0d\00\00\00\a4\06\00\00\f4\01\00\00,\06\00\00\00\00\00\00\18\06\00\00\05\00\00\00\0e\00\00\00\0f\00\00\00\10\00\00\00\11\00\00\00\a4\06\00\00\09\03\00\00,\06\00\00|\06\00\00\0e\04\00\00\d8\06\00\00'\04\00\00\00\00\00\00\01\00\00\00$\06\00\00\00\00\00\00\a4\06\00\00E\04\00\00\c0\07\00\00\a4\06\00\00f\04\00\00D\06\00\00\a4\06\00\00\88\04\00\00D\06\00\00\a4\06\00\00\aa\04\00\00\5c\06\00\00\00\00\00\00P\06\00\00\13\00\00\00\14\00\00\00\15\00\00\00\16\00\00\00\17\00\00\00\18\00\00\00\19\00\00\00\1a\00\00\00\00\00\00\00\c4\06\00\00\13\00\00\00\1b\00\00\00\15\00\00\00\16\00\00\00\17\00\00\00\1c\00\00\00\1d\00\00\00\1e\00\00\00\a4\06\00\00\ce\04\00\00P\06\00\00\00\00\00\00\f8\06\00\00\13\00\00\00\1f\00\00\00\15\00\00\00\16\00\00\00\17\00\00\00 \00\00\00!\00\00\00\22\00\00\00\a4\06\00\00\f3\04\00\00P\06\00\00\00\00\00\00H\07\00\00\02\00\00\00#\00\00\00$\00\00\00\00\00\00\00T\07\00\00\02\00\00\00%\00\00\00&\00\00\00\00\00\00\00@\07\00\00\02\00\00\00'\00\00\00(\00\00\00|\06\00\00\19\05\00\00\a4\06\00\00&\05\00\00@\07\00\00\a4\06\00\003\05\00\00H\07\00\00\00\00\00\00\88\07\00\00\01\00\00\00)\00\00\00*\00\00\00\00\00\00\00\b4\07\00\00\00\00\00\00+\00\00\00\04\00\00\00\a4\06\00\00L\05\00\00@\07\00\00\00\00\00\00\a8\07\00\00\01\00\00\00,\00\00\00*\00\00\00\a4\06\00\00\5c\05\00\00\88\07\00\00\a4\06\00\00m\05\00\00@\07\00\00|\06\00\00\7f\05\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00"))
