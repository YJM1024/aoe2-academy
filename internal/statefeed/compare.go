package statefeed

import (
	"fmt"
	"math"
	"reflect"
	"slices"
)

// FirstDifference identifies the first field in stable declaration and row
// order. Float bit patterns and list presence are part of the evidence.
func FirstDifference(a, b Frame) string {
	if a.AtMS != b.AtMS {
		return "AtMS"
	}
	if a.Window != b.Window {
		return "Window"
	}
	for i := 0; i < min(len(a.Entities), len(b.Entities)); i++ {
		if !equalEntity(&a.Entities[i], &b.Entities[i]) {
			return fmt.Sprintf("Entities[%d]%s", i, diff(reflect.ValueOf(a.Entities[i]), reflect.ValueOf(b.Entities[i])))
		}
	}
	if len(a.Entities) != len(b.Entities) || (a.Entities == nil) != (b.Entities == nil) {
		return "Entities"
	}
	if path := diff(reflect.ValueOf(a.Players), reflect.ValueOf(b.Players)); path != "" {
		return "Players" + path
	}
	if path := diff(reflect.ValueOf(a.Events), reflect.ValueOf(b.Events)); path != "" {
		return "Events" + path
	}
	if (a.Fog == nil) != (b.Fog == nil) || len(a.Fog) != len(b.Fog) {
		return "Fog"
	}
	for i := range a.Fog {
		if a.Fog[i] != b.Fog[i] {
			return fmt.Sprintf("Fog[%d]%s", i, diff(reflect.ValueOf(a.Fog[i]), reflect.ValueOf(b.Fog[i])))
		}
	}
	return ""
}

func same[T comparable](a, b *T) bool { return a == b || a != nil && b != nil && *a == *b }
func sameFloat(a, b *float32) bool {
	return a == b || a != nil && b != nil && math.Float32bits(*a) == math.Float32bits(*b)
}
func equalEntity(a, b *Entity) bool {
	return a.ID == b.ID &&
		a.Generation == b.Generation &&
		a.Row == b.Row &&
		a.OwnerID == b.OwnerID &&
		a.MasterID == b.MasterID &&
		a.RefMasterID == b.RefMasterID &&
		a.Model == b.Model &&
		a.DuctType == b.DuctType &&
		a.DoppleFlag == b.DoppleFlag &&
		same(a.CreatedMS, b.CreatedMS) &&
		same(a.DeletedMS, b.DeletedMS) &&
		sameFloat(a.X, b.X) &&
		sameFloat(a.Y, b.Y) &&
		sameFloat(a.Z, b.Z) &&
		sameFloat(a.Facing, b.Facing) &&
		same(a.State, b.State) &&
		same(a.InsideObjID, b.InsideObjID) &&
		same(a.Built, b.Built) &&
		same(a.QueueID, b.QueueID) &&
		sameFloat(a.WorkDone, b.WorkDone) &&
		same(a.HeldType, b.HeldType) &&
		sameFloat(a.HeldAmount, b.HeldAmount) &&
		same(a.LastSeenMS, b.LastSeenMS) &&
		a.SeenWindow == b.SeenWindow &&
		a.Remembered == b.Remembered &&
		(a.LastSeen == nil) == (b.LastSeen == nil) &&
		slices.EqualFunc(a.LastSeen, b.LastSeen, same[uint32]) &&
		(a.Action == b.Action || diff(reflect.ValueOf(a.Action), reflect.ValueOf(b.Action)) == "")
}

func diff(a, b reflect.Value) string {
	if !a.IsValid() || !b.IsValid() {
		if a.IsValid() != b.IsValid() {
			return ".missing"
		}
		return ""
	}
	if a.Type() != b.Type() {
		return ".type"
	}
	switch a.Kind() {
	case reflect.Pointer, reflect.Interface:
		return diff(a.Elem(), b.Elem())
	case reflect.Struct:
		for i := 0; i < a.NumField(); i++ {
			if p := diff(a.Field(i), b.Field(i)); p != "" {
				return "." + a.Type().Field(i).Name + p
			}
		}
	case reflect.Slice:
		if a.IsNil() != b.IsNil() || a.Len() != b.Len() {
			return ".length"
		}
		for i := 0; i < a.Len(); i++ {
			if p := diff(a.Index(i), b.Index(i)); p != "" {
				return fmt.Sprintf("[%d]%s", i, p)
			}
		}
	case reflect.Map:
		if a.IsNil() != b.IsNil() || a.Len() != b.Len() {
			return ".keys"
		}
		keys := make([]string, 0, a.Len())
		for it := a.MapRange(); it.Next(); {
			keys = append(keys, it.Key().String())
		}
		slices.Sort(keys)
		for _, key := range keys {
			k := reflect.ValueOf(key)
			if p := diff(a.MapIndex(k), b.MapIndex(k)); p != "" {
				return "[" + key + "]" + p
			}
		}
	case reflect.Float32:
		if math.Float32bits(float32(a.Float())) != math.Float32bits(float32(b.Float())) {
			return ".value"
		}
	default:
		if !a.Equal(b) {
			return ".value"
		}
	}
	return ""
}
