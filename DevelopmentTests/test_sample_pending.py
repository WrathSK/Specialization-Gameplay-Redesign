"""7D. Exercise both C2 transports and receivers. Packet loss is injected locally."""
import unittest

import test_refactor_s9e2 as samples


def client(kind):
    if kind == "industry":
        vm = samples.real_industry()
        vm.execute("""
        ui=ExposedMembers.SPC_IndustryBackground
        target=districts[12];tile=13
        function seen()return d.ReadBase(0,cities[2])end
        """)
    else:
        vm = samples.cross()
        vm.execute(samples.ADAPT)
        vm.execute("""
        districts[13].base=6;nativeEvent('LoadScreenClose');pulse(2)
        ui=ExposedMembers.SPC_ResearchCrossBackground
        target=districts[13];tile=14
        function seen()return d.samples[0].rows['1:13'].yields.CULTURE end
        """)
    vm.execute("""
    function change(x)target.base=x;nativeEvent('ImprovementChanged',tile,1,7,9);pulse()end
    function idle()
     local a,n,r=ui.attempts,sends,adjReads
     pulse(100)
     assert(a==ui.attempts and sends==n and adjReads==r and ui.pending==0)
    end
    assert(seen()==6 and ui.pending==0)
    ack=d.responses[0];start=sends
    """)
    return vm


class Sampling(unittest.TestCase):
    def both(self, code):
        for kind in ("industry", "cross"):
            with self.subTest(kind=kind):
                client(kind).execute(code)

    def test_unsent_change_returns_to_verified_value(self):
        self.both("""
        sync=false;change(10)
        local dropped=queue[#queue]
        change(6)
        assert(ui.state=='PENDING' and ui.pending==1)
        tick(6);pulse()
        assert(ui.state=='IDLE' and ui.pending==0 and sends==start+1)
        assert(seen()==6 and d.responses[0]==ack)
        d.Receive(0,dropped)
        assert(seen()==6 and d.responses[0]==ack)
        idle()
        sync=true;change(11);pulse()
        assert(seen()==11 and sends==start+2 and ui.state=='ACCEPTED')
        idle()
        """)

    def test_confirmed_change_requires_real_delivery_of_return(self):
        self.both("""
        sync=false;change(10);change(6)
        local packet=queue[#queue]
        d.Receive(0,packet)
        assert(seen()==10)
        sync=true;pulse(2)
        assert(seen()==6 and sends==start+2 and ui.state=='ACCEPTED')
        idle()
        """)

    def test_full_timeout_exhausts_without_work_and_new_input_can_send(self):
        self.both("""
        sync=false;change(10)
        local reads=adjReads
        for i=1,3 do tick(6);pulse()end
        assert(ui.state=='RETRY_EXHAUSTED' and ui.pending==0)
        assert(sends==start+3 and seen()==6 and adjReads==reads)
        idle()
        d.Receive(0,queue[#queue])
        assert(d.responses[0]==ack and seen()==6)
        change(10);assert(sends==start+3)
        sync=true;change(11);pulse(2)
        assert(seen()==11 and sends==start+4)
        idle()
        """)

    def test_unavailable_requires_fresh_equal_proof(self):
        self.both("""
        unavailable=true;change(6)
        assert(d.responses[0].status=='UNAVAILABLE')
        unavailable=false;change(6);pulse(2)
        assert(seen()==6 and sends==start+2)
        assert(d.responses[0].status=='UNCHANGED' and d.responses[0].seq>ack.seq)
        idle()
        """)

    def test_turn_change_never_deduplicates_against_old_proof(self):
        self.both("""
        sync=false;change(10);change(6)
        turn=turn+1;sync=true;pulse(2)
        assert(sends==start+2 and seen()==6 and d.samples[0].turn==turn)
        assert(d.responses[0].seq>ack.seq)
        idle()
        """)

    def test_cached_failed_sample_keeps_the_cause_without_extra_getters(self):
        self.both("""
        unavailable=true;change(6)
        local original=ui.error;local reads=adjReads
        assert(original:find('NATIVE_NOT_READY'))
        pulse(4)
        assert(ui.error==original and ui.state=='UNAVAILABLE' and sends==start+3)
        assert(adjReads==reads and seen()==6)
        idle()
        unavailable=false;change(6);pulse()
        assert(ui.error==nil and seen()==6 and d.responses[0].status=='UNCHANGED')
        idle()
        """)
