from insights_selinux import (
    CONTAINER_FILE_SEARCH_DENIAL,
    EXPECTED_SHADOW_FILE_DENIAL,
    avc_skips_for_test,
)


def test_auditctl_skip_applies_to_all_insights_selinux_tests():
    """
    :id: 3f8f290a-8504-4de1-9989-9ff5cec17078
    :title: auditctl AVC skip applies to all insights SELinux tests
    :description:
        Check that the auditctl_t read denial on the audit log skip is
        present in the AVC skip list for both the unconfined registration
        test and test_selinux_core_context, i.e. the skip is not test-scoped.
    :casecomponent: insights-client
    :subsystemteam: rhel-sst-csi-client-tools
    """
    expected = {
        "fields": {
            "subj": "system_u:system_r:auditctl_t:s0",
            "permission": "read",
            "obj": "system_u:object_r:auditd_log_t:s0",
        }
    }

    assert expected in avc_skips_for_test("test_register_unconfined_t_no_context_change")
    assert expected in avc_skips_for_test("test_selinux_core_context")


def test_cloud_what_cache_skip_applies_to_all_insights_tests():
    """
    :id: 3872617a-cd48-4e7b-9b5a-a015cef69928
    :title: cloud-what cache write AVC skip applies to all insights tests
    :description:
        Check that the insights_core_t openat write denial on the
        cloud_what_var_cache_t cache directory skip is present in the AVC
        skip list for test_register_with_ros.
    :casecomponent: insights-client
    :subsystemteam: rhel-sst-csi-client-tools
    """
    expected = {
        "fields": {
            "subj": "system_u:system_r:insights_core_t:s0",
            "syscall": "openat",
            "permission": "write",
            "obj": "unconfined_u:object_r:cloud_what_var_cache_t:s0",
        }
    }

    assert expected in avc_skips_for_test("test_register_with_ros")


def test_container_file_search_skip_matches_optional_mcs_categories():
    """
    :id: af217c6a-8cb7-41f0-8335-47bb839f639e
    :title: container_file_t search AVC skip matches optional MCS categories
    :description:
        Image-mode TF workdirs label container_file_t with MCS; exact field
        skips miss. Check that the regex-based skip matches the AVC with and
        without MCS categories on the tcontext and does not match an
        unrelated denial.
    :casecomponent: insights-client
    :subsystemteam: rhel-sst-csi-client-tools
    """
    without_mcs = (
        "type=AVC msg=audit(01/01/26 00:00:00.000:1) : "
        "avc:  denied  { search } for  pid=1 comm=insights-client "
        "name=work-plansxxxxxx "
        "scontext=system_u:system_r:insights_client_t:s0 "
        "tcontext=system_u:object_r:container_file_t:s0 "
        "tclass=dir permissive=0"
    )
    with_mcs = (
        "type=AVC msg=audit(01/01/26 00:00:00.000:2) : "
        "avc:  denied  { search } for  pid=1 comm=insights-client "
        "name=work-plansxxxxxx "
        "scontext=system_u:system_r:insights_client_t:s0 "
        "tcontext=system_u:object_r:container_file_t:s0:c72,c422 "
        "tclass=dir permissive=0"
    )
    unrelated = (
        "type=AVC msg=audit(01/01/26 00:00:00.000:3) : "
        "avc:  denied  { write } for  pid=1 comm=insights-client "
        "name=insights-client.pid "
        "scontext=system_u:system_r:insights_client_t:s0 "
        "tcontext=system_u:object_r:var_run_t:s0 "
        "tclass=file permissive=0"
    )

    assert CONTAINER_FILE_SEARCH_DENIAL.search(without_mcs)
    assert CONTAINER_FILE_SEARCH_DENIAL.search(with_mcs)
    assert CONTAINER_FILE_SEARCH_DENIAL.search(unrelated) is None
    assert {"regex": CONTAINER_FILE_SEARCH_DENIAL} in avc_skips_for_test(
        "test_client_checkin_unregistered"
    )


def test_selinux_core_context_skips_are_test_scoped():
    """
    :id: b70f0926-3356-4178-93fd-0ba59cc4e5e9
    :title: SELinux core context AVC skips are scoped to test_selinux_core_context
    :description:
        Check that the insights_core_t setfscreate and inotify_add_watch
        skips and the shadow_t file denial regex are present in the AVC skip
        list for test_selinux_core_context but not for ordinary tests.
    :casecomponent: insights-client
    :subsystemteam: rhel-sst-csi-client-tools
    """
    ordinary_test_skips = avc_skips_for_test("test_register_unconfined_t_no_context_change")
    core_context_skips = avc_skips_for_test("test_selinux_core_context")

    core_only_fields = [
        {
            "subj": "system_u:system_r:insights_core_t:s0",
            "syscall": "write",
            "permission": "setfscreate",
            "obj": "system_u:system_r:insights_core_t:s0",
        },
        {
            "subj": "system_u:system_r:insights_core_t:s0",
            "syscall": "inotify_add_watch",
            "permission": "watch",
        },
    ]
    for fields in core_only_fields:
        assert {"fields": fields} not in ordinary_test_skips
        assert {"fields": fields} in core_context_skips

    assert {"regex": EXPECTED_SHADOW_FILE_DENIAL} not in ordinary_test_skips
    assert {"regex": EXPECTED_SHADOW_FILE_DENIAL} in core_context_skips
