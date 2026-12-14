package engine

// Per-side consecutive orders before any presentation sampling. Preserve
// source order on ties. These patterns assert neither execution nor location.
func (b *behaviorBuilder) orderRuns() {
	type run struct {
		family  string
		indexes []int
		refs    []Ref
	}
	var runs [9]run
	flush := func(r *run) {
		if len(r.indexes) >= 3 {
			b.pattern("repeat_"+r.family, r.indexes, r.refs)
		}
		*r = run{}
	}
	for i, a := range b.Actions {
		if a.Status != "ordered" || a.Side < 1 || a.Side > 8 {
			continue
		}
		family := ""
		switch a.Kind {
		case "build_order", "buildwall_order":
			family = "build"
		case "queue_order", "multiqueue_order":
			family = "queue"
		case "buy_order", "buycommodity_order", "sell_order", "sellcommodity_order":
			family = "trade"
		case "move_order", "attackmove_order", "patrol_order":
			family = "move"
		case "research_order":
			family = "research"
		case "setgatherpoint_order", "gather_point_order":
			family = "rally"
		}
		r := &runs[a.Side]
		if r.family != family || len(r.refs) > 0 && a.Start-r.refs[len(r.refs)-1].At > 5000 {
			flush(r)
		}
		if family != "" {
			r.family = family
			r.indexes = append(r.indexes, i)
			r.refs = append(r.refs, a.Evidence[0])
		}
	}
	for i := range runs {
		flush(&runs[i])
	}
}
