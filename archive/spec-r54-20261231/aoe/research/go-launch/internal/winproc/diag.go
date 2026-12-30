package winproc

import (
	"fmt"
	"unsafe"

	"golang.org/x/sys/windows"
)

// TokenAndJobFacts summarizes the current process token and job object. It is
// diagnostic only and explains why two runs of the same binary (e.g. one from
// the workspace and one from %TEMP%) may see different process sets.
func TokenAndJobFacts() map[string]any {
	out := map[string]any{}
	tok := windows.GetCurrentProcessToken()
	readU32 := func(class uint32) (uint32, error) {
		var v uint32
		var n uint32
		err := windows.GetTokenInformation(tok, class, (*byte)(unsafe.Pointer(&v)), uint32(unsafe.Sizeof(v)), &n)
		return v, err
	}
	// Token information classes from winnt.h.
	const (
		tokenElevationType                = 18
		tokenElevation                    = 20
		tokenHasRestrictions              = 21
		tokenIntegrityLevel               = 25
		tokenIsAppContainer               = 29
		tokenIsLessPrivilegedAppContainer = 32
	)
	if v, err := readU32(tokenElevationType); err == nil {
		names := map[uint32]string{0: "Default", 1: "Full", 2: "Limited"}
		out["elevation_type"] = map[string]any{"code": v, "name": firstNonEmpty(names[v], "Unknown")}
	} else {
		out["elevation_type_error"] = err.Error()
	}
	if v, err := readU32(tokenElevation); err == nil {
		out["elevated"] = v != 0
	} else {
		out["elevated_error"] = err.Error()
	}
	if v, err := readU32(tokenHasRestrictions); err == nil {
		out["has_restrictions"] = v != 0
	} else {
		out["has_restrictions_error"] = err.Error()
	}
	if v, err := readU32(tokenIsAppContainer); err == nil {
		out["is_appcontainer"] = v != 0
	} else {
		out["is_appcontainer_error"] = err.Error()
	}
	if v, err := readU32(tokenIsLessPrivilegedAppContainer); err == nil {
		out["is_less_privileged_appcontainer"] = v != 0
	} else {
		out["is_less_privileged_appcontainer_error"] = err.Error()
	}
	if restricted, err := tok.IsRestricted(); err == nil {
		out["is_token_restricted"] = restricted
	} else {
		out["is_token_restricted_error"] = err.Error()
	}
	// TOKEN_MANDATORY_LABEL { SID_AND_ATTRIBUTES { PSID Sid; DWORD Attributes; } }
	type sidAndAttributes struct {
		Sid        *windows.SID
		Attributes uint32
	}
	type tokenMandatoryLabel struct {
		Label sidAndAttributes
	}
	var buf [256]byte
	var n uint32
	if err := windows.GetTokenInformation(tok, tokenIntegrityLevel, &buf[0], uint32(len(buf)), &n); err == nil {
		tml := (*tokenMandatoryLabel)(unsafe.Pointer(&buf[0]))
		if tml.Label.Sid != nil {
			if s := tml.Label.Sid.String(); s != "" {
				out["integrity_sid"] = s
				rid := map[string]string{
					"S-1-16-0":     "Untrusted",
					"S-1-16-4096":  "Low",
					"S-1-16-8192":  "Medium",
					"S-1-16-8448":  "MediumPlus",
					"S-1-16-12288": "High",
					"S-1-16-16384": "System",
					"S-1-16-20480": "ProtectedProcess",
				}[s]
				out["integrity_level"] = firstNonEmpty(rid, "UnknownRID")
			}
		}
	} else {
		out["integrity_error"] = err.Error()
	}
	// Job object: class 3 = JobObjectBasicProcessIdList.
	type pidListHeader struct {
		Assigned   uint32
		InList     uint32
		ProcessIDs [8192]uintptr
	}
	job := &pidListHeader{}
	var retLen uint32
	err := windows.QueryInformationJobObject(0, 3, uintptr(unsafe.Pointer(job)), uint32(unsafe.Sizeof(*job)), &retLen)
	if err != nil {
		out["job_process_list_error"] = err.Error()
	} else {
		n := int(job.InList)
		if n > len(job.ProcessIDs) {
			n = len(job.ProcessIDs)
		}
		pids := make([]uint32, 0, n)
		for i := 0; i < n; i++ {
			pids = append(pids, uint32(job.ProcessIDs[i]))
		}
		out["job"] = map[string]any{
			"assigned_processes": job.Assigned,
			"pid_list_count":     job.InList,
			"pid_list":           pids,
			"pid_list_truncated": int(job.InList) > len(job.ProcessIDs),
		}
	}
	return out
}

func firstNonEmpty(vals ...string) string {
	for _, v := range vals {
		if v != "" {
			return v
		}
	}
	return ""
}

// FormatTokenSummary renders a short human-readable line for logs.
func FormatTokenSummary(facts map[string]any) string {
	return fmt.Sprintf("appcontainer=%v restricted=%v integrity=%v job_pids=%v",
		facts["is_appcontainer"], facts["is_token_restricted"], facts["integrity_level"], facts["job"])
}
