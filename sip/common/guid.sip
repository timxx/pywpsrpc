/**
 * Copyright (c) 2020-2026 Weitian Leung
 *
 * This file is part of pywpsrpc.
 *
 * This file is distributed under the MIT License.
 * See the LICENSE file for details.
 *
*/


struct GUID
{
    uint32 Data1;
    uint16 Data2;
    uint16 Data3;

    SIP_PYLIST Data4 /TypeHint="List[byte]"/
    {
        %GetCode
            sipPy = sipConvertToTypedArray((void *)sipCpp->Data4, 0, "B", 1, 8, SIP_READ_ONLY);
        %End
        %SetCode
            if (!PyList_Check(sipPy) || PyList_Size(sipPy) != 8)
            {
                PyErr_SetString(PyExc_ValueError,
                    "GUID.Data4 requires a list of 8 unsigned bytes");
                sipErr = 1;
            }
            else
            {
                unsigned char data[8] = { 0 };
                for (int i = 0; i < 8; ++i)
                {
                    PyObject *obj = PyList_GetItem(sipPy, i);
                    long value = PyLong_AsLong(obj);
                    if (value == -1 && PyErr_Occurred())
                    {
                        sipErr = 1;
                        break;
                    }
                    if (value < -128 || value > 255)
                    {
                        PyErr_SetString(PyExc_ValueError,
                            "GUID.Data4 values must be in the range -128 to 255");
                        sipErr = 1;
                        break;
                    }
                    data[i] = static_cast<unsigned char>(value);
                }

                if (!sipErr)
                    memcpy(sipCpp->Data4, data, sizeof(data));
            }
        %End
    };

    GUID(uint32 data1, uint16 data2, uint16 data3, SIP_PYLIST data4);
    %MethodCode
        sipCpp = new GUID();
        sipCpp->Data1 = a0;
        sipCpp->Data2 = a1;
        sipCpp->Data3 = a2;

        Py_ssize_t count = PyList_Size(a3);
        if (count > 8)
            count = 8;

        for (int i = 0; i < count; ++i)
        {
            PyObject *obj = PyList_GetItem(a3, i);
            long value = PyLong_AsLong(obj);
            if (value == -1 && PyErr_Occurred())
            {
                delete sipCpp;
                return nullptr;
            }
            if (value < -128 || value > 255)
            {
                PyErr_SetString(PyExc_ValueError,
                    "GUID.Data4 values must be in the range -128 to 255");
                delete sipCpp;
                return nullptr;
            }
            sipCpp->Data4[i] = static_cast<unsigned char>(value);
        }

        for (int i = count; i < 8; ++i)
            sipCpp->Data4[i] = 0;
    %End

    GUID(SIP_PYOBJECT str /TypeHint="str"/);
    %MethodCode
        const char *str = sipString_AsASCIIString(&a0);
        if (!str || strlen(str) != 36)
            return nullptr;

        sipCpp = new GUID();
        sscanf(str, "%08x-%04hx-%04hx-%02hhx%02hhx-%02hhx%02hhx%02hhx%02hhx%02hhx%02hhx",
            &sipCpp->Data1, &sipCpp->Data2, &sipCpp->Data3,
            &sipCpp->Data4[0], &sipCpp->Data4[1], &sipCpp->Data4[2],
            &sipCpp->Data4[3], &sipCpp->Data4[4], &sipCpp->Data4[5],
            &sipCpp->Data4[6], &sipCpp->Data4[7]);
    %End

    SIP_PYOBJECT __repr__() const /TypeHint="str"/;
    %MethodCode
        sipRes = PyUnicode_FromFormat("%08x-%04x-%04x-%02x%02x-%02x%02x%02x%02x%02x%02x",
            sipCpp->Data1, sipCpp->Data2, sipCpp->Data3,
            sipCpp->Data4[0], sipCpp->Data4[1],
            sipCpp->Data4[2], sipCpp->Data4[3], sipCpp->Data4[4],
            sipCpp->Data4[5], sipCpp->Data4[6], sipCpp->Data4[7]);
    %End
};

typedef GUID IID;
typedef GUID CLSID;
typedef const GUID& REFGUID;
typedef const IID& REFIID;
typedef const CLSID& REFCLSID;
