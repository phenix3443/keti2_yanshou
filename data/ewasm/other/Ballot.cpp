namespace NS_chsimu_Ballot_6 {
struct __prlt_Ballot {
    uint64_t contract_id = 0;
    prlrt::__prlt___block __prli___block;
    prlrt::__prlt___transaction __prli___transaction;
    prlrt::__prlt___event __prli___event;
    prlrt::__prlt___debug __prli___debug;
    
    #define EXPAND_STRUCT_MEMBER_LIST\
        EXPAND_STRUCT_MEMBER((__prlt_string), __prli_name)\
        SPLITTER\
        EXPAND_STRUCT_MEMBER((__prlt_uint64), __prli_totalVotedWeight)
    #define STRUCT_MEMBER_COUNT 2
    #define STRUCT_INTERNAL_NAME __prlt_Proposal__
    #define STRUCT_NAME __prlt_Proposal
    #include "include/define_struct.h"
    
    #define EXPAND_STRUCT_MEMBER_LIST\
        EXPAND_STRUCT_MEMBER((__prlt_string), __prli_topVoted)\
        SPLITTER\
        EXPAND_STRUCT_MEMBER((__prlt_uint32), __prli_case)
    #define STRUCT_MEMBER_COUNT 2
    #define STRUCT_INTERNAL_NAME __prlt_BallotResult__
    #define STRUCT_NAME __prlt_BallotResult
    #include "include/define_struct.h"
    
    __prlt_address __prli_controller;
    __prlt_uint32 __prli_current_case;
    __prlt_array<__prlt_Ballot::__prlt_Proposal> __prli_proposals;
    __prlt_Ballot::__prlt_BallotResult __prli_last_result;
    __prlt_uint32 __prli_shardGatherRatio;
    
    __prlt_array<__prlt_uint64> __prli_votedWeights;
    
    __prlt_uint64 __prli_weight;
    __prlt_uint32 __prli_voted_case;
    
    __prlt_uint64 __prli___id() { return contract_id; }
    __prlt_bool __prli___valid()  { return prlrt::contract_has_template(contract_id, -1); }
    __prlt_address __prli___address() { __prlt_address ret; ret.SetAsContract(contract_id); return ret; }
    __prlt_token __prli___mint(__prlt_uint64 id, __prlt_bigint amount) { return prlrt::mint(id, amount); }
    __prlt_bool __prli___burn(__prlt_token burn_token) { return prlrt::burn(burn_token); }
    void __prli_shardGather_reset() { prlrt::burn_gas_function_call();
        __prli_shardGatherRatio = __prlt_uint32(0);
    }
    __prlt_bool __prli_shardGather_isCompleted() { prlrt::burn_gas_function_call();
        return __prli_shardGatherRatio == __prlt_uint32(0x80000000);
    }
    __prlt_bool __prli_shardGather_gather() { prlrt::burn_gas_function_call();
        __prli_shardGatherRatio += __prlt_uint32(0x80000000)  >>  __prlt_uint32(__prlt_uint32(2));
        return __prli_shardGatherRatio == __prlt_uint32(0x80000000);
    }
    __prlt_bool __prli_is_voting() { prlrt::burn_gas_function_call();
        return __prli_last_result->__prli_case < __prli_current_case;
    }
    void __prli_setWeight(__prlt_uint64 __prli_w) { prlrt::burn_gas_function_call();
        __prli_weight = __prli_w;
    }
    void __prli_init(__prlt_array<__prlt_string> __prli_names) { prlrt::burn_gas_function_call();
        prlrt::relay_global(4, __prli_names);
        __prli___debug.__prli_print(60, "string", __prlt_string("EOC init: "), "array(string)", __prli_names);
    }
    __prlt_bool __prli_vote(__prlt_uint32 __prli_proposal_index, __prlt_uint32 __prli_case_num) { prlrt::burn_gas_function_call();
        if (__prli_case_num == __prli_current_case && __prli_case_num > __prli_voted_case && __prli_proposal_index < __prli_proposals.__prli_length()) {
            __prli_voted_case = __prli_case_num;
            __prli___debug.__prli_print(67, "string", __prlt_string("Vote: "), "uint32", __prli_proposal_index);
            __prli_votedWeights.__prli_set_length(__prli_proposals.__prli_length());
            __prli_votedWeights[__prli_proposal_index] += __prli_weight;
            return __prlt_bool(true);
        }
        __prli___debug.__prli_print(79, "string", __prlt_string("Vote: "), "uint32", __prli_proposal_index, "string", __prlt_string(" failed"));
        return __prlt_bool(false);
    }
    void __prli_finalize() { prlrt::burn_gas_function_call();
        prlrt::relay_global(5);
    }
    void __prli___relaylambda_4_init(__prlt_array<__prlt_string> __prli_names) { prlrt::burn_gas_function_call();
        __prli___debug.__prli_print(49, "string", __prlt_string("global: "), "array(string)", __prli_names);
        for (__prlt_uint32 __prli_i = __prlt_uint32(0); __prli_i < __prli_names.__prli_length(); __prli_i++) { prlrt::burn_gas_loop();
            __prlt_Ballot::__prlt_Proposal __prli_proposal;
            __prli_proposal->__prli_name = __prli_names[__prli_i];
            __prli_proposal->__prli_totalVotedWeight = __prlt_uint64(0ull);
            __prli_proposals.__prli_push(__prli_proposal);
        }
        __prli_current_case++;
        __prli_last_result->__prli_case = __prlt_uint32(0);
        __prli_last_result->__prli_topVoted = __prlt_string("");
    }
    void __prli___relaylambda_5_finalize() { prlrt::burn_gas_function_call();
        __prli___debug.__prli_print(88, "string", __prlt_string("In global"));
        __prli_shardGather_reset();
        prlrt::relay_shards(6);
    }
    void __prli___relaylambda_6_finalize() { prlrt::burn_gas_function_call();
        __prli___debug.__prli_print(92, "string", __prlt_string("Shard Vote: "), "array(uint64)", __prli_votedWeights);
        prlrt::relay_global(7, __prli_votedWeights);
    }
    void __prli___relaylambda_7_finalize(__prlt_array<__prlt_uint64> __prli_shardVotes) { prlrt::burn_gas_function_call();
        for (__prlt_uint32 __prli_i = __prlt_uint32(0); __prli_i < __prli_shardVotes.__prli_length(); __prli_i++) { prlrt::burn_gas_loop();
            __prli_proposals[__prli_i]->__prli_totalVotedWeight += (__prlt_uint64(__prli_shardVotes[__prli_i]));
        }
        if (__prli_shardGather_gather()) {
            __prli___debug.__prli_print(103, "string", __prlt_string("votes: "), "array(chsimu.Ballot.Proposal)", __prli_proposals);
            __prli_last_result->__prli_case = __prli_current_case;
            __prlt_uint64 __prli_w = __prlt_uint64(0ull);
            for (__prlt_uint32 __prli_i = __prlt_uint32(0); __prli_i < __prli_proposals.__prli_length(); __prli_i++) { prlrt::burn_gas_loop();
                if (__prli_proposals[__prli_i]->__prli_totalVotedWeight > __prli_w) {
                    __prli_last_result->__prli_topVoted = __prli_proposals[__prli_i]->__prli_name;
                    __prli_w = __prli_proposals[__prli_i]->__prli_totalVotedWeight;
                }
            }
            __prli___debug.__prli_print(116, "string", __prlt_string("result: "), "string", __prli_last_result->__prli_topVoted, "string", __prlt_string(", case: "), "uint32", __prli_last_result->__prli_case);
        }
    }
};

extern "C" {
    API_EXPORT uint32_t Contract_chsimu_Ballot_6_TransactionCallEntry(void *pContractInstance, uint32_t functionId, const uint8_t *args, uint32_t args_size) {
        try {
            if (pContractInstance) ((__prlt_Ballot *)pContractInstance)->__prli___transaction.import_supplied_tokens();
            switch (functionId){
            case 0:
            {
                __prlt_uint64 arg0;
                if (!arg0.map_from_serialized_data(args, args_size, true)) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Ballot *)pContractInstance)->__prli_setWeight(arg0);
                break;
            }
            case 1:
            {
                __prlt_array<__prlt_string> arg0;
                if (!arg0.map_from_serialized_data(args, args_size, true)) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Ballot *)pContractInstance)->__prli_init(arg0);
                break;
            }
            case 2:
            {
                __prlt_uint32 arg0;
                if (!arg0.map_from_serialized_data(args, args_size, true)) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                __prlt_uint32 arg1;
                if (!arg1.map_from_serialized_data(args, args_size, true)) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) 
                {
                    __prlt_bool ret = ((__prlt_Ballot *)pContractInstance)->__prli_vote(arg0, arg1);
                    prlrt::report_return_value("bool", ret);
                }
                break;
            }
            case 3:
            {
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Ballot *)pContractInstance)->__prli_finalize();
                break;
            }
            case 4:
            {
                __prlt_array<__prlt_string> arg0;
                if (!arg0.map_from_serialized_data(args, args_size, true)) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Ballot *)pContractInstance)->__prli___relaylambda_4_init(arg0);
                break;
            }
            case 5:
            {
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Ballot *)pContractInstance)->__prli___relaylambda_5_finalize();
                break;
            }
            case 6:
            {
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Ballot *)pContractInstance)->__prli___relaylambda_6_finalize();
                break;
            }
            case 7:
            {
                __prlt_array<__prlt_uint64> arg0;
                if (!arg0.map_from_serialized_data(args, args_size, true)) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (args_size != 0) return uint32_t(prlrt::ExecutionError::ArgumentDeserializationFailure);
                if (pContractInstance) ((__prlt_Ballot *)pContractInstance)->__prli___relaylambda_7_finalize(arg0);
                break;
            }
            default: return uint32_t(prlrt::ExecutionError::FunctionNotFound);
            }
        } catch (prlrt::gcl_exception &e) {
            return uint32_t(prlrt::ExecutionError::RuntimeException) | (uint32_t(e.type()) << 8);
        } catch (...) {
            return uint32_t(prlrt::ExecutionError::RuntimeException) | (uint32_t(prlrt::ExceptionType::UnknownException) << 8);
        }
        
        if (pContractInstance) ((__prlt_Ballot *)pContractInstance)->__prli___transaction.clear_supplied_tokens();
        return uint32_t(prlrt::ExecutionError::NoError);
    }
    
    API_EXPORT uint32_t Contract_chsimu_Ballot_6_ContractCallEntry(void *pContractInstance, uint32_t functionId, const void **ptrs, uint32_t numPtrs) {
        return uint32_t(prlrt::ExecutionError::RuntimeException) | (uint32_t(prlrt::ExceptionType::CrossCallFunctionNotFound) << 8);
    }
    
    API_EXPORT void Contract_chsimu_Ballot_6_InitTables() {
    }
    
    API_EXPORT void* Contract_chsimu_Ballot_6_CreateInstance(prlrt::IRuntimeInterface *pInterface, uint64_t curContractId, const uint64_t *importedContractIds, uint32_t numImportedContracts, uint64_t gas_limit) {
        prlrt::RemainingGas = gas_limit;
        if (numImportedContracts != 0) return nullptr;
        prlrt::g_executionEngineInterface = pInterface;
#if !defined(__wasm32__) && !defined(__APPLE__)
        __prlt_Ballot *ret = (__prlt_Ballot *)prlrt::g_memory_pool.allocate(sizeof(__prlt_Ballot));
#else
        __prlt_Ballot *ret = new __prlt_Ballot;
#endif
        ret = new (ret) __prlt_Ballot;
        if (ret) ret->contract_id = curContractId;
        return ret;
    }
    
    API_EXPORT void Contract_chsimu_Ballot_6_DestroyInstance(void *pContract) {
        prlrt::disable_burn_gas();
#if !defined(__wasm32__) && !defined(__APPLE__)
        ((__prlt_Ballot *)pContract)->~__prlt_Ballot();
        prlrt::g_memory_pool.deallocate(pContract, sizeof(__prlt_Ballot));
#else
        delete (__prlt_Ballot *)pContract;
#endif
        prlrt::enable_burn_gas();
    }
    
    API_EXPORT bool Contract_chsimu_Ballot_6_MapContractContextToInstance(void *pInstance, prlrt::ContractContextType type, uint8_t *buffer, uint32_t bufferSize) {
        __prlt_Ballot *pClassInst = (__prlt_Ballot *)pInstance;
        const uint8_t *read_ptr = buffer;
        prlrt::serialize_size_type readbuf_size = prlrt::serialize_size_type(bufferSize);
        try{
            switch (type) {
            case prlrt::ContractContextType::Global:
                if (!prlrt::util_rip_struct_serialized_header(5, read_ptr, readbuf_size)) return false;
                if (!pClassInst->__prli_controller.map_from_serialized_data(read_ptr, readbuf_size, false)) return false;
                if (!pClassInst->__prli_current_case.map_from_serialized_data(read_ptr, readbuf_size, false)) return false;
                if (!pClassInst->__prli_proposals.map_from_serialized_data(read_ptr, readbuf_size, false)) return false;
                if (!pClassInst->__prli_last_result.map_from_serialized_data(read_ptr, readbuf_size, false)) return false;
                if (!pClassInst->__prli_shardGatherRatio.map_from_serialized_data(read_ptr, readbuf_size, false)) return false;
                if (readbuf_size != 0) return false;
                return true;
            case prlrt::ContractContextType::Shard:
                if (!prlrt::util_rip_struct_serialized_header(1, read_ptr, readbuf_size)) return false;
                if (!pClassInst->__prli_votedWeights.map_from_serialized_data(read_ptr, readbuf_size, false)) return false;
                if (readbuf_size != 0) return false;
                return true;
            case prlrt::ContractContextType::Address:
                if (!prlrt::util_rip_struct_serialized_header(2, read_ptr, readbuf_size)) return false;
                if (!pClassInst->__prli_weight.map_from_serialized_data(read_ptr, readbuf_size, false)) return false;
                if (!pClassInst->__prli_voted_case.map_from_serialized_data(read_ptr, readbuf_size, false)) return false;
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
    
    API_EXPORT uint32_t Contract_chsimu_Ballot_6_GetContractContextSerializeSize(void *pInstance, prlrt::ContractContextType type) {
        __prlt_Ballot *pClassInst = (__prlt_Ballot *)pInstance;
        uint32_t ret = 0;
        try{
            switch (type) {
            case prlrt::ContractContextType::Global:
                ret += pClassInst->__prli_controller.get_serialize_size();
                ret += pClassInst->__prli_current_case.get_serialize_size();
                ret += pClassInst->__prli_proposals.get_serialize_size();
                ret += pClassInst->__prli_last_result.get_serialize_size();
                ret += pClassInst->__prli_shardGatherRatio.get_serialize_size();
                ret += 24;
                return ret;
            case prlrt::ContractContextType::Shard:
                ret += pClassInst->__prli_votedWeights.get_serialize_size();
                ret += 8;
                return ret;
            case prlrt::ContractContextType::Address:
                ret += pClassInst->__prli_weight.get_serialize_size();
                ret += pClassInst->__prli_voted_case.get_serialize_size();
                ret += 12;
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
    
    API_EXPORT uint32_t Contract_chsimu_Ballot_6_SerializeOutContractContext(void *pInstance, prlrt::ContractContextType type, uint8_t *buffer) {
        __prlt_Ballot *pClassInst = (__prlt_Ballot *)pInstance;
        uint8_t *write_ptr = buffer;
        prlrt::serialize_size_type item_size = 0;
        
        try {
            switch (type) {
            case prlrt::ContractContextType::Global:
                ((uint32_t*)buffer)[0] = (5 << 4) | 3;
                write_ptr = buffer + 24;
                item_size = pClassInst->__prli_controller.get_serialize_size(); pClassInst->__prli_controller.serialize_out(write_ptr, false); write_ptr += item_size; ((uint32_t*)buffer)[1] = uint32_t(write_ptr - buffer - 8);
                item_size = pClassInst->__prli_current_case.get_serialize_size(); pClassInst->__prli_current_case.serialize_out(write_ptr, false); write_ptr += item_size; ((uint32_t*)buffer)[2] = uint32_t(write_ptr - buffer - 12);
                item_size = pClassInst->__prli_proposals.get_serialize_size(); pClassInst->__prli_proposals.serialize_out(write_ptr, false); write_ptr += item_size; ((uint32_t*)buffer)[3] = uint32_t(write_ptr - buffer - 16);
                item_size = pClassInst->__prli_last_result.get_serialize_size(); pClassInst->__prli_last_result.serialize_out(write_ptr, false); write_ptr += item_size; ((uint32_t*)buffer)[4] = uint32_t(write_ptr - buffer - 20);
                item_size = pClassInst->__prli_shardGatherRatio.get_serialize_size(); pClassInst->__prli_shardGatherRatio.serialize_out(write_ptr, false); write_ptr += item_size; ((uint32_t*)buffer)[5] = uint32_t(write_ptr - buffer - 24);
                break;
            case prlrt::ContractContextType::Shard:
                ((uint32_t*)buffer)[0] = (1 << 4) | 3;
                write_ptr = buffer + 8;
                item_size = pClassInst->__prli_votedWeights.get_serialize_size(); pClassInst->__prli_votedWeights.serialize_out(write_ptr, false); write_ptr += item_size; ((uint32_t*)buffer)[1] = uint32_t(write_ptr - buffer - 8);
                break;
            case prlrt::ContractContextType::Address:
                ((uint32_t*)buffer)[0] = (2 << 4) | 3;
                write_ptr = buffer + 12;
                item_size = pClassInst->__prli_weight.get_serialize_size(); pClassInst->__prli_weight.serialize_out(write_ptr, false); write_ptr += item_size; ((uint32_t*)buffer)[1] = uint32_t(write_ptr - buffer - 8);
                item_size = pClassInst->__prli_voted_case.get_serialize_size(); pClassInst->__prli_voted_case.serialize_out(write_ptr, false); write_ptr += item_size; ((uint32_t*)buffer)[2] = uint32_t(write_ptr - buffer - 12);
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
    API_EXPORT uint32_t Contract_chsimu_Ballot_6_InitGasTable(uint16_t* gas_cost_tbl, uint8_t gas_tbl_size) {
        prlrt::gas_costs = gas_cost_tbl;
        return uint32_t(prlrt::ExecutionError::NoError);
    }
    API_EXPORT uint64_t Contract_chsimu_Ballot_6_GetRemainingGas() {
        return prlrt::RemainingGas;
    }
    API_EXPORT uint32_t Contract_chsimu_Ballot_6_SetRemainingGas(uint64_t remainingGas) {
        prlrt::RemainingGas = remainingGas;
        return uint32_t(prlrt::ExecutionError::NoError);
    }
    API_EXPORT uint32_t Contract_chsimu_Ballot_6_CommitJournaledStates(void* pInstance, bool isGlobalContext) {
        __prlt_Ballot *pClassInst = (__prlt_Ballot *)pInstance;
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

