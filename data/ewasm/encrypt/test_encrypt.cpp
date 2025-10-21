namespace NS_chsimu_Encrypt_6 {
struct __prlt_Encrypt {
    uint64_t contract_id = 0;
    prlrt::__prlt___block __prli___block;
    prlrt::__prlt___transaction __prli___transaction;
    prlrt::__prlt___event __prli___event;
    prlrt::__prlt___debug __prli___debug;
    
    __prlt_array<__prlt_uint8> __prli_m;
    __prlt_string __prli_pk;
    __prlt_string __prli_puk;
    
    __prlt_uint64 __prli___id() { return contract_id; }
    __prlt_bool __prli___valid()  { return prlrt::contract_has_template(contract_id, -1); }
    __prlt_address __prli___address() { __prlt_address ret; ret.SetAsContract(contract_id); return ret; }
    __prlt_token __prli___mint(__prlt_uint64 id, __prlt_bigint amount) { return prlrt::mint(id, amount); }
    __prlt_bool __prli___burn(__prlt_token burn_token) { return prlrt::burn(burn_token); }
    void __prli_setM(__prlt_array<__prlt_uint8> __prli_im) { prlrt::burn_gas_function_call();
        __prli_m = __prli_im;
    }
    void __prli_setPk(__prlt_string __prli_ipk) { prlrt::burn_gas_function_call();
        __prli_pk = __prli_ipk;
    }
    void __prli_setPuk(__prlt_string __prli_ipuk) { prlrt::burn_gas_function_call();
        __prli_puk = __prli_ipuk;
    }
    void __prli_testSM1() { prlrt::burn_gas_function_call();
        __prlt_array<__prlt_uint8> __prli_encrypted = __prli___util.__prli_sm1_encrypt(__prli_m, __prli___util.__prli_base64_decode(__prli_pk));
        __prlt_array<__prlt_uint8> __prli_decrypted = __prli___util.__prli_sm1_decrypt(__prli_encrypted, __prli___util.__prli_base64_decode(__prli_pk));
        __prli___debug.__prli_assert(__prli_m[(__prlt_uint32(__prlt_int32(0)))] == __prli_decrypted[(__prlt_uint32(__prlt_int32(0)))], 20, "string", __prlt_string("data != decrypted"));
        __prli___debug.__prli_print(21, "string", __prlt_string("testSM1 success"));
    }
    void __prli_TestSM2() { prlrt::burn_gas_function_call();
        __prlt_array<__prlt_uint8> __prli_sign = __prli___util.__prli_sm2_sign(__prli_m, __prli___util.__prli_base64_decode(__prli_pk));
        __prli___debug.__prli_assert(__prli___util.__prli_sm2_verify(__prli_m, __prli_sign, __prli___util.__prli_base64_decode(__prli_puk)), 26, "string", __prlt_string("verify failed"));
        __prli___debug.__prli_print(27, "string", __prlt_string("testSM2 success"));
    }
    void __prli_testSM3() { prlrt::burn_gas_function_call();
        __prlt_array<__prlt_uint8> __prli_hashed = __prli___util.__prli_sm3(__prli_m);
        __prli___debug.__prli_print(33, "string", __prlt_string("testSM3 hash result: "), "string", __prli___util.__prli_hex_encode(__prli_hashed));
    }
    void __prli_testSM4() { prlrt::burn_gas_function_call();
        __prlt_array<__prlt_uint8> __prli_encrypted = __prli___util.__prli_sm4_encrypt(__prli_m, __prli___util.__prli_base64_decode(__prli_pk));
        __prlt_array<__prlt_uint8> __prli_decrypted = __prli___util.__prli_sm4_decrypt(__prli_encrypted, __prli___util.__prli_base64_decode(__prli_pk));
        __prli___debug.__prli_assert(__prli_m[(__prlt_uint32(__prlt_int32(0)))] == __prli_decrypted[(__prlt_uint32(__prlt_int32(0)))], 39, "string", __prlt_string("data != decrypted"));
        __prli___debug.__prli_print(40, "string", __prlt_string("testSM4 success"));
    }
};

extern "C" {
    API_EXPORT uint32_t Contract_chsimu_Encrypt_6_TransactionCallEntry(void *pContractInstance, uint32_t functionId, const uint8_t *args, uint32_t args_size) {
        try {
            if (pContractInstance) ((__prlt_Encrypt *)pContractInstance)->__prli___transaction.import_supplied_tokens();
            switch (functionId){
            case 0:
            {
                __prlt_array<__prlt_uint8> arg0;
                if (!arg0.map_from_serialized_data(args, args_size, true)) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Encrypt *)pContractInstance)->__prli_setM(arg0);
                break;
            }
            case 1:
            {
                __prlt_string arg0;
                if (!arg0.map_from_serialized_data(args, args_size, true)) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Encrypt *)pContractInstance)->__prli_setPk(arg0);
                break;
            }
            case 2:
            {
                __prlt_string arg0;
                if (!arg0.map_from_serialized_data(args, args_size, true)) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Encrypt *)pContractInstance)->__prli_setPuk(arg0);
                break;
            }
            case 3:
            {
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Encrypt *)pContractInstance)->__prli_testSM1();
                break;
            }
            case 4:
            {
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Encrypt *)pContractInstance)->__prli_TestSM2();
                break;
            }
            case 5:
            {
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Encrypt *)pContractInstance)->__prli_testSM3();
                break;
            }
            case 6:
            {
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Encrypt *)pContractInstance)->__prli_testSM4();
                break;
            }
            default: return uint32_t(prlrt::ExecutionError::FunctionNotFound);
            }
        } catch (prlrt::gcl_exception &e) {
            return uint32_t(prlrt::ExecutionError::RuntimeException) | (uint32_t(e.type()) << 8);
        } catch (...) {
            return uint32_t(prlrt::ExecutionError::RuntimeException) | (uint32_t(prlrt::ExceptionType::UnknownException) << 8);
        }
        
        if (pContractInstance) ((__prlt_Encrypt *)pContractInstance)->__prli___transaction.clear_supplied_tokens();
        return uint32_t(prlrt::ExecutionError::NoError);
    }
    
    API_EXPORT uint32_t Contract_chsimu_Encrypt_6_ContractCallEntry(void *pContractInstance, uint32_t functionId, const void **ptrs, uint32_t numPtrs) {
        return uint32_t(prlrt::ExecutionError::RuntimeException) | (uint32_t(prlrt::ExceptionType::CrossCallFunctionNotFound) << 8);
    }
    
    API_EXPORT void Contract_chsimu_Encrypt_6_InitTables() {
    }
    
    API_EXPORT void* Contract_chsimu_Encrypt_6_CreateInstance(prlrt::IRuntimeInterface *pInterface, uint64_t curContractId, const uint64_t *importedContractIds, uint32_t numImportedContracts, uint64_t gas_limit) {
        prlrt::RemainingGas = gas_limit;
        if (numImportedContracts != 0) return nullptr;
        prlrt::g_executionEngineInterface = pInterface;
#if !defined(__wasm32__) && !defined(__APPLE__)
        __prlt_Encrypt *ret = (__prlt_Encrypt *)prlrt::g_memory_pool.allocate(sizeof(__prlt_Encrypt));
#else
        __prlt_Encrypt *ret = new __prlt_Encrypt;
#endif
        ret = new (ret) __prlt_Encrypt;
        if (ret) ret->contract_id = curContractId;
        return ret;
    }
    
    API_EXPORT void Contract_chsimu_Encrypt_6_DestroyInstance(void *pContract) {
        prlrt::disable_burn_gas();
#if !defined(__wasm32__) && !defined(__APPLE__)
        ((__prlt_Encrypt *)pContract)->~__prlt_Encrypt();
        prlrt::g_memory_pool.deallocate(pContract, sizeof(__prlt_Encrypt));
#else
        delete (__prlt_Encrypt *)pContract;
#endif
        prlrt::enable_burn_gas();
    }
    
    API_EXPORT bool Contract_chsimu_Encrypt_6_MapContractContextToInstance(void *pInstance, prlrt::ContractContextType type, uint8_t *buffer, uint32_t bufferSize) {
        __prlt_Encrypt *pClassInst = (__prlt_Encrypt *)pInstance;
        const uint8_t *read_ptr = buffer;
        prlrt::serialize_size_type readbuf_size = prlrt::serialize_size_type(bufferSize);
        try{
            switch (type) {
            case prlrt::ContractContextType::Global:
                if (readbuf_size != 0) return false;
                return true;
            case prlrt::ContractContextType::Shard:
                if (readbuf_size != 0) return false;
                return true;
            case prlrt::ContractContextType::Address:
                if (!prlrt::util_rip_struct_serialized_header(3, read_ptr, readbuf_size)) return false;
                if (!pClassInst->__prli_m.map_from_serialized_data(read_ptr, readbuf_size, false)) return false;
                if (!pClassInst->__prli_pk.map_from_serialized_data(read_ptr, readbuf_size, false)) return false;
                if (!pClassInst->__prli_puk.map_from_serialized_data(read_ptr, readbuf_size, false)) return false;
                if (readbuf_size != 0) return false;
                return true;
            case prlrt::ContractContextType::Uint32:
                if (readbuf_size != 0) return false;
                return true;
            case prlrt::ContractContextType::Uint64:
                if (readbuf_size != 0) return false;
                return true;
            case prlrt::ContractContextType::Uint96:
                if (readbuf_size != 0) return false;
                return true;
            case prlrt::ContractContextType::Uint128:
                if (readbuf_size != 0) return false;
                return true;
            case prlrt::ContractContextType::Uint160:
                if (readbuf_size != 0) return false;
                return true;
            case prlrt::ContractContextType::Uint256:
                if (readbuf_size != 0) return false;
                return true;
            case prlrt::ContractContextType::Uint512:
                if (readbuf_size != 0) return false;
                return true;
            default:
                return false;
            }
        } catch (prlrt::gcl_exception &e) {
            return false;
        }
        return false;
    }
    
    API_EXPORT uint32_t Contract_chsimu_Encrypt_6_GetContractContextSerializeSize(void *pInstance, prlrt::ContractContextType type) {
        __prlt_Encrypt *pClassInst = (__prlt_Encrypt *)pInstance;
        uint32_t ret = 0;
        try{
            switch (type) {
            case prlrt::ContractContextType::Global:
                return ret;
            case prlrt::ContractContextType::Shard:
                return ret;
            case prlrt::ContractContextType::Address:
                ret += pClassInst->__prli_m.get_serialize_size();
                ret += pClassInst->__prli_pk.get_serialize_size();
                ret += pClassInst->__prli_puk.get_serialize_size();
                ret += 16;
                return ret;
            case prlrt::ContractContextType::Uint32:
                return ret;
            case prlrt::ContractContextType::Uint64:
                return ret;
            case prlrt::ContractContextType::Uint96:
                return ret;
            case prlrt::ContractContextType::Uint128:
                return ret;
            case prlrt::ContractContextType::Uint160:
                return ret;
            case prlrt::ContractContextType::Uint256:
                return ret;
            case prlrt::ContractContextType::Uint512:
                return ret;
            default:
                return ret;
            }
        } catch (prlrt::gcl_exception &e) {
            ret = 0xffffffff;
        }
        return ret;
    }
    
    API_EXPORT uint32_t Contract_chsimu_Encrypt_6_SerializeOutContractContext(void *pInstance, prlrt::ContractContextType type, uint8_t *buffer) {
        __prlt_Encrypt *pClassInst = (__prlt_Encrypt *)pInstance;
        uint8_t *write_ptr = buffer;
        prlrt::serialize_size_type item_size = 0;
        
        try {
            switch (type) {
            case prlrt::ContractContextType::Global:
                break;
            case prlrt::ContractContextType::Shard:
                break;
            case prlrt::ContractContextType::Address:
                ((uint32_t*)buffer)[0] = (3 << 4) | 3;
                write_ptr = buffer + 16;
                item_size = pClassInst->__prli_m.get_serialize_size(); pClassInst->__prli_m.serialize_out(write_ptr, false); write_ptr += item_size; ((uint32_t*)buffer)[1] = uint32_t(write_ptr - buffer - 8);
                item_size = pClassInst->__prli_pk.get_serialize_size(); pClassInst->__prli_pk.serialize_out(write_ptr, false); write_ptr += item_size; ((uint32_t*)buffer)[2] = uint32_t(write_ptr - buffer - 12);
                item_size = pClassInst->__prli_puk.get_serialize_size(); pClassInst->__prli_puk.serialize_out(write_ptr, false); write_ptr += item_size; ((uint32_t*)buffer)[3] = uint32_t(write_ptr - buffer - 16);
                break;
            case prlrt::ContractContextType::Uint32:
                break;
            case prlrt::ContractContextType::Uint64:
                break;
            case prlrt::ContractContextType::Uint96:
                break;
            case prlrt::ContractContextType::Uint128:
                break;
            case prlrt::ContractContextType::Uint160:
                break;
            case prlrt::ContractContextType::Uint256:
                break;
            case prlrt::ContractContextType::Uint512:
                break;
            default: return uint32_t(prlrt::ExecutionError::SerializeOutUnknownContextClass);
            }
        } catch (prlrt::gcl_exception &e) {
            return uint32_t(prlrt::ExecutionError::RuntimeException) | (uint32_t(e.type()) << 8);
        }
        
        return uint32_t(prlrt::ExecutionError::NoError);
    }
    API_EXPORT uint32_t Contract_chsimu_Encrypt_6_InitGasTable(uint16_t* gas_cost_tbl, uint8_t gas_tbl_size) {
        prlrt::gas_costs = gas_cost_tbl;
        return uint32_t(prlrt::ExecutionError::NoError);
    }
    API_EXPORT uint64_t Contract_chsimu_Encrypt_6_GetRemainingGas() {
        return prlrt::RemainingGas;
    }
    API_EXPORT uint32_t Contract_chsimu_Encrypt_6_SetRemainingGas(uint64_t remainingGas) {
        prlrt::RemainingGas = remainingGas;
        return uint32_t(prlrt::ExecutionError::NoError);
    }
    API_EXPORT uint32_t Contract_chsimu_Encrypt_6_CommitJournaledStates(void* pInstance, bool isGlobalContext) {
        __prlt_Encrypt *pClassInst = (__prlt_Encrypt *)pInstance;
        try{
            if(isGlobalContext) {
            }
            else {
            }
        } catch (prlrt::gcl_exception &e) {
            return uint32_t(prlrt::ExecutionError::RuntimeException) | (uint32_t(e.type()) << 8);
        }
        
        return uint32_t(prlrt::ExecutionError::NoError);
    }
}

}

